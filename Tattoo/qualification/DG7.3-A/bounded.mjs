// Fixed-size byte buffer for a qualification probe. No request.clone()/tee().
export async function bounded(stream, limit) {
  const bytes = new Uint8Array(limit);
  const reader = stream.getReader();
  let used = 0;
  try {
    while (true) {
      const {value, done} = await reader.read();
      if (done) return bytes.subarray(0, used);
      if (value.length > limit - used) {
        await reader.cancel();
        throw new RangeError('byte limit');
      }
      bytes.set(value, used);
      used += value.length;
    }
  } finally {
    reader.releaseLock();
  }
}
