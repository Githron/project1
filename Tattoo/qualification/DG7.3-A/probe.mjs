// Synthetic, loopback-only harness. No application routes or real identities.
import {bounded} from './bounded.mjs';

export default {
  async fetch(request, env) {
    const path = new URL(request.url).pathname;
    if (path === '/health') return new Response('ready');
    if (path === '/batch' && request.method === 'POST') {
      const db = env.DB;
      const statement = sql => db.prepare(sql);
      await db.batch([
        statement('CREATE TABLE gallery(rev INTEGER NOT NULL)'),
        statement('INSERT INTO gallery VALUES(0)'),
        statement('CREATE TABLE guard(ok INTEGER CHECK(ok=1))'),
      ]);
      const check = rev => statement('INSERT INTO guard VALUES ((SELECT rev FROM gallery) IS ?)').bind(rev);
      await db.batch([check(0), statement('DELETE FROM guard'), statement('UPDATE gallery SET rev=1')]);
      let rejected = false;
      try {
        await db.batch([statement('UPDATE gallery SET rev=2'), check(0), statement('UPDATE gallery SET rev=3')]);
      } catch (error) {
        // An unrelated batch failure is not evidence that the revision guard fired.
        if (![error.message, error.cause?.message].some(message => message?.includes('CHECK constraint failed: ok=1'))) {
          throw error;
        }
        rejected = true;
      }
      return Response.json({rejected, revision:await statement('SELECT rev FROM gallery').first('rev')});
    }
    if (path === '/image' && request.method === 'POST') {
      const input = await bounded(request.body, 8*2**20);
      // This endpoint receives ONLY the driver's generated fixture. No public ingress.
      const stream = () => new ReadableStream({start(c) { c.enqueue(input); c.close(); }});
      const info = await env.IMAGES.info(stream());
      if (info.format !== 'image/jpeg') return new Response('unexpected input', {status:422});
      for (const [name, edge, cap] of [['display',1920,5*2**20], ['thumb',640,2**20]]) {
        const result = await env.IMAGES.input(stream()).transform({width:edge,height:edge,fit:'scale-down'})
          .output({format:'image/webp',quality:82,anim:false});
        const response = result.response();
        if (!response.ok || response.headers.get('Content-Type') !== 'image/webp') throw Error('format');
        const bytes = await bounded(response.body, cap);
        await env.BUCKET.put(name, bytes);
      }
      return new Response('pair written');
    }
    if (['/thumb','/display'].includes(path) && request.method === 'GET') {
      const obj = await env.BUCKET.get(path.slice(1));
      if (obj) return new Response(obj.body, {headers:{'Content-Type':'image/webp'}});
    }
    return new Response(null, {status:404});
  },
};
