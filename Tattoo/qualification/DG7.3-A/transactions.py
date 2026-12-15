"""Disposable SQLite experiments, not migrations or HTTP handlers."""
import json
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier

MIB = 2**20
CAP = 512 * MIB
PAIR = 6 * MIB
SCHEMA = """
CREATE TABLE gallery(id INTEGER PRIMARY KEY CHECK(id=1), rev INTEGER NOT NULL);
INSERT INTO gallery VALUES(1,0);
CREATE TABLE audit(rev INTEGER PRIMARY KEY);
CREATE TABLE photo(id INTEGER PRIMARY KEY, pos INTEGER UNIQUE CHECK(pos>0),
  state TEXT NOT NULL CHECK(state IN ('published','draft','deleted')),
  slot INTEGER UNIQUE CHECK(slot BETWEEN 1 AND 5),
  CHECK(slot IS NULL OR state='published'), CHECK((pos IS NULL)=(state='deleted')));
CREATE TRIGGER photo_cap BEFORE INSERT ON photo WHEN NEW.state!='deleted' AND
  (SELECT count(*) FROM photo WHERE state!='deleted')>=250
  BEGIN SELECT RAISE(ABORT,'photo limit'); END;
CREATE TABLE charge(id INTEGER PRIMARY KEY, kind TEXT NOT NULL
  CHECK(kind IN ('ready','retiring','reserved')), bytes INTEGER NOT NULL CHECK(bytes>=0));
CREATE TRIGGER reserve BEFORE INSERT ON charge WHEN NEW.kind='reserved' BEGIN
  SELECT CASE WHEN (SELECT count(*) FROM charge WHERE kind='reserved')>=2
    THEN RAISE(ABORT,'parallel limit') END;
  SELECT CASE WHEN NEW.bytes!=6291456 OR
    (SELECT coalesce(sum(bytes),0) FROM charge)+NEW.bytes>536870912
    THEN RAISE(ABORT,'storage limit') END;
END;
"""
# A CHECK failure rejects the statement. The transaction owner must roll back
# the batch; D1's documented batch semantics need a separate workerd check.
ASSERTION = "INSERT INTO guard(ok) VALUES ((SELECT rev FROM gallery WHERE id=1) IS ?)"
GUARD = "CREATE TABLE guard(ok INTEGER NOT NULL CHECK(ok=1))"


class Transactions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "isolated.db"
        self.db = sqlite3.connect(self.path)
        self.addCleanup(self.db.close)
        self.db.executescript(SCHEMA + GUARD + ";")
        self.db.executemany("INSERT INTO photo VALUES(?,?,'published',?)",
                            [(1, 1, 1), (2, 2, 2), (3, 3, None)])
        self.db.commit()

    def batch(self, db, rev, writes):
        with db:
            db.execute(ASSERTION, (rev,))
            db.execute("DELETE FROM guard")
            writes(db)
            db.execute("UPDATE gallery SET rev=rev+1")
            db.execute("INSERT INTO audit SELECT rev FROM gallery")

    def race(self, action):
        start = Barrier(2)

        def writer(i):
            db = sqlite3.connect(self.path)
            try:
                start.wait(timeout=5)
                with db:
                    action(db, i)
                return "commit"
            except sqlite3.IntegrityError as error:
                return str(error)
            finally:
                db.close()

        with ThreadPoolExecutor(2) as pool:
            return sorted(pool.map(writer, [1, 2]))

    def test_revision_race_and_late_failure(self):
        def edit(db, i):
            self.batch(db, 0, lambda conn: conn.execute("UPDATE photo SET slot=NULL WHERE id=?", (i,)))
        outcomes = self.race(edit)
        self.assertEqual(outcomes, ["CHECK constraint failed: ok=1", "commit"])
        self.assertEqual(self.db.execute("SELECT count(slot) FROM photo").fetchone(), (1,))

        def fail(db):
            db.execute("UPDATE photo SET slot=NULL")
            db.execute("UPDATE photo SET pos=1 WHERE id=2")
        with self.assertRaises(sqlite3.IntegrityError):
            self.batch(self.db, 1, fail)
        self.assertEqual(self.db.execute("SELECT count(slot) FROM photo").fetchone(), (1,))
        self.assertEqual(self.db.execute("SELECT rev FROM gallery").fetchall(), [(1,)])
        self.assertEqual(self.db.execute("SELECT rev FROM audit").fetchall(), [(1,)])

    def test_order_and_reader_isolation(self):
        observer = sqlite3.connect(self.path)
        self.addCleanup(observer.close)

        def reorder(db):
            ids = [3, 2, 1]
            active = [r[0] for r in db.execute("SELECT id FROM photo WHERE pos IS NOT NULL")]
            self.assertEqual(sorted(ids), sorted(active))
            db.execute("UPDATE photo SET pos=pos+250 WHERE pos IS NOT NULL")
            self.assertEqual(observer.execute("SELECT id FROM photo ORDER BY pos").fetchall(), [(1,), (2,), (3,)])
            db.execute("""UPDATE photo SET pos=1+j.key FROM json_each(?) j
                          WHERE photo.id=j.value""", (json.dumps(ids),))
        self.batch(self.db, 0, reorder)
        self.assertEqual(observer.execute("SELECT id FROM photo ORDER BY pos").fetchall(), [(3,), (2,), (1,)])
        self.assertEqual(observer.execute("SELECT id FROM photo WHERE slot IS NOT NULL ORDER BY slot").fetchall(), [(1,), (2,)])
        for sql in ["UPDATE photo SET slot=1 WHERE id=2", "UPDATE photo SET slot=6 WHERE id=2",
                    "UPDATE photo SET state='draft' WHERE id=1", "UPDATE photo SET pos=0 WHERE id=1"]:
            with self.assertRaises(sqlite3.IntegrityError):
                self.batch(self.db, 1, lambda db: db.execute(sql))

    def test_permutation_gate_and_slot_compaction(self):
        # Already shape-checked integer IDs: two anti-joins establish set
        # equality; count(distinct) alone would accept duplicate entries.
        match = """WITH ids AS (SELECT value AS id FROM json_each(?)),
                   live AS (SELECT id FROM photo WHERE pos IS NOT NULL)
                   INSERT INTO guard SELECT
                     NOT EXISTS(SELECT id FROM live EXCEPT SELECT id FROM ids)
                     AND NOT EXISTS(SELECT id FROM ids EXCEPT SELECT id FROM live)
                     AND (SELECT count(*)=count(DISTINCT id) FROM ids)"""
        for ids in [[2, 3], [1, 2, 3, 4], [1, 2, 3, 3]]:
            with self.assertRaises(sqlite3.IntegrityError):
                self.batch(self.db, 0, lambda db: db.execute(match, (json.dumps(ids),)))
        def compact(db):
            db.execute(match, ("[3,1,2]",))
            db.execute("DELETE FROM guard")
            db.execute("UPDATE photo SET slot=NULL")
            db.execute("UPDATE photo SET slot=1+j.key FROM json_each('[3,2]') j WHERE photo.id=j.value")
        self.batch(self.db, 0, compact)
        self.assertEqual(self.db.execute("SELECT id,slot FROM photo ORDER BY pos").fetchall(),
                         [(1, None), (2, 2), (3, 1)])

    def test_exact_fit_race_with_retiring_bytes(self):
        self.db.executemany("INSERT INTO charge(kind,bytes) VALUES(?,?)",
                            [('ready', CAP-PAIR-12345), ('retiring', 12345)])
        self.db.commit()
        reserve = "INSERT INTO charge(kind,bytes) VALUES('reserved',6291456)"
        self.assertEqual(self.race(lambda db, _: db.execute(reserve)), ["commit", "storage limit"])
        self.assertEqual(self.db.execute("SELECT sum(bytes) FROM charge").fetchone(), (CAP,))

    def test_one_byte_short_parallel_and_warning(self):
        self.db.execute("INSERT INTO charge VALUES(1,'ready',?)", (CAP-PAIR+1,))
        reserve = "INSERT INTO charge(kind,bytes) VALUES('reserved',6291456)"
        with self.assertRaisesRegex(sqlite3.IntegrityError, "storage limit"):
            self.db.execute(reserve)
        threshold = (4*CAP+4)//5
        for used, warning in [(threshold-1, 0), (threshold, 1), (threshold+1, 1)]:
            self.db.execute("UPDATE charge SET bytes=?", (used,))
            self.assertEqual(self.db.execute("SELECT sum(bytes)*5>=? FROM charge", (4*CAP,)).fetchone(), (warning,))
        self.db.execute(reserve)
        self.db.execute(reserve)
        with self.assertRaisesRegex(sqlite3.IntegrityError, "parallel limit"):
            self.db.execute(reserve)

    def test_photo_cap_allows_retirement(self):
        self.db.executemany("INSERT INTO photo VALUES(?,?,'draft',NULL)", [(i, i) for i in range(4,251)])
        insert = "INSERT INTO photo VALUES(251,250,'draft',NULL)"
        with self.assertRaisesRegex(sqlite3.IntegrityError, "photo limit"):
            self.db.execute(insert)
        self.db.execute("UPDATE photo SET state='deleted',pos=NULL WHERE id=250")
        self.db.execute(insert)
        self.assertEqual(self.db.execute("SELECT count(pos) FROM photo").fetchone(), (250,))


if __name__ == "__main__":
    unittest.main(verbosity=2)
