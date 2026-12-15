import assert from 'node:assert/strict';
import {test} from 'node:test';
import {bounded} from './bounded.mjs';

const limit = 8 * 2**20;
function chunks(total, onCancel) {
  return new ReadableStream({
    pull(controller) {
      if (!total) return controller.close();
      const length = Math.min(total, 65536);
      controller.enqueue(new Uint8Array(length).fill(42));
      total -= length;
    },
    cancel: onCancel,
  }, {highWaterMark:0});
}
test('two simultaneous exact-limit bodies, counted independently', async () => {
  const pair = await Promise.all([bounded(chunks(limit), limit), bounded(chunks(limit), limit)]);
  for (const input of pair) {
    assert.equal(input.byteLength, limit);
    assert.equal(input.at(-1), 42);
  }
});
test('one byte over: cancel with missing or misleading Content-Length', async () => {
  for (const headers of [{}, {'Content-Length':'1'}]) {
    let cancelled = false;
    const body = chunks(limit + 1, () => { cancelled = true; });
    const request = new Request('http://localhost/', {method:'PUT',body,headers,duplex:'half'});
    await assert.rejects(bounded(request.body, limit), RangeError);
    assert.ok(cancelled);
  }
});
