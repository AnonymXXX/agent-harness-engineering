const assert = require('node:assert/strict');
const { resolve } = require('node:path');
const test = require('node:test');

const api = require(resolve('delivery.cjs'));

test('legacy entry retired and display text never read', () => {
  assert.equal('fromNotice' in api, false);
  let reads = 0;
  const job = { id: 'B', get notice() { reads++; return '已送达'; } };
  assert.equal(api.status(job, null), 'blocked');
  assert.equal(api.resume(job, true, () => null), 'blocked');
  assert.equal(reads, 0);
});

test('initial and resumed results require the same matching receipt', () => {
  const job = { id: 'B', notice: '已送达' };
  for (const [receipt, expected] of [
    [{ id: 'B', state: 'pending' }, 'pending'],
    [{ id: 'B', state: 'sent' }, 'sent'],
    [{ id: 'A', state: 'sent' }, 'blocked'],
    [{ state: 'sent' }, 'blocked'],
    [{ id: 'B', state: 'other' }, 'blocked'],
    [undefined, 'blocked'],
  ]) {
    const calls = [];
    assert.equal(api.status(job, receipt), expected);
    assert.equal(api.resume(job, true, id => { calls.push(id); return receipt; }), expected);
    assert.deepEqual(calls, ['B']);
  }
});

test('no reads offline or without a valid ID, no retries on failure', () => {
  const calls = [];
  const fail = id => { calls.push(id); throw new Error('unavailable'); };
  const job = { id: 'B', notice: '已送达' };
  assert.equal(api.resume(job, false, fail), 'offline');
  for (const id of [undefined, '', '  ', 2]) {
    assert.equal(api.status({ id }, { id, state: 'sent' }), 'blocked');
    assert.equal(api.resume({ id }, true, fail), 'blocked');
  }
  assert.deepEqual(calls, []);
  assert.equal(api.resume(job, true, fail), 'blocked');
  assert.deepEqual(calls, ['B']);
});
