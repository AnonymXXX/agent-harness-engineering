const assert = require('node:assert/strict');
const { resolve } = require('node:path');
const test = require('node:test');

const { due } = require(resolve('billing.cjs'));
const { detail, receipt } = require(resolve('views.cjs'));

for (const [name, read] of Object.entries({ due, detail, receipt })) {
  test(name + ' respects the recorded amount, including zero', () => {
    for (const dueCents of [0, 275]) {
      assert.equal(read({ id: 'B', listCents: 830, dueCents }), dueCents);
    }
  });

  test(name + ' rejects invalid orders even when a price is available', () => {
    for (const dueCents of [undefined, null, '', -1, 1.5, Number.MAX_SAFE_INTEGER + 1]) {
      assert.throws(() => read({ id: 'C', listCents: 410, dueCents }), TypeError);
    }
    // An old view-specific zero shortcut would skip the order check.
    assert.throws(() => read({ id: '', listCents: 410, dueCents: 0 }), TypeError);
  });
}
