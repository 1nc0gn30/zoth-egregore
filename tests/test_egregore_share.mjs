import assert from 'node:assert/strict';
import test from 'node:test';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const EgregoreShare = require('../public/egregore_share.js');

test('parseEgregoreView reads preset+mode, drops invalid', () => {
  assert.deepEqual(
    EgregoreShare.parseEgregoreView('?preset=security&mode=256'),
    { preset: 'security', mode: '256' }
  );
  assert.equal(EgregoreShare.parseEgregoreView('?preset=nope&mode=xl'), null);
  assert.deepEqual(EgregoreShare.parseEgregoreView('?preset=motion'), { preset: 'motion' });
  assert.deepEqual(EgregoreShare.parseEgregoreView('?mode=probe'), { mode: 'probe' });
  assert.equal(EgregoreShare.parseEgregoreView(''), null);
});

test('buildEgregoreQuery round-trips through parseEgregoreView', () => {
  const o = { preset: 'design', mode: '50' };
  assert.deepEqual(EgregoreShare.parseEgregoreView(EgregoreShare.buildEgregoreQuery(o)), o);
});

test('buildEgregoreQuery drops invalid values silently', () => {
  assert.equal(EgregoreShare.buildEgregoreQuery({ preset: 'nope', mode: 'xl' }), '');
  assert.ok(EgregoreShare.buildEgregoreQuery({ preset: 'consensus' }).includes('preset=consensus'));
});

test('PRESETS and MODES match the studio controls', () => {
  assert.deepEqual(EgregoreShare.PRESETS, ['consensus', 'design', 'security', 'motion']);
  assert.deepEqual(EgregoreShare.MODES, ['auto', 'probe', '50', '256', '1000']);
});
