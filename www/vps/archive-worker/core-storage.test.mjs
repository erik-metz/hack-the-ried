import { test } from 'node:test';
import assert from 'node:assert/strict';
import { CORE_ROWS, ROWS, PROJECTION_ALIASES, projectionCopy } from './canonical.mjs';

test('compact monthly export reads the authoritative core without a legacy union', () => {
  assert.match(CORE_ROWS, /FROM readings r JOIN measurement_definitions d/);
  assert.doesNotMatch(CORE_ROWS, /FROM sensor_data/);
  assert.doesNotMatch(CORE_ROWS, /UNION ALL/);
  assert.match(CORE_ROWS, /samples ORDER BY sort_time,sort_id$/);
});

test('legacy projections use the same alias pairs as the download endpoint', () => {
  assert.deepEqual(PROJECTION_ALIASES.map(alias => alias.name), ['ttn-gateway', 'opensensemap', 'water-gauge']);
  const sql = projectionCopy({ sensor: 's', metric: 'm', unit: 'u', basis: 'b', time: 't', value: 'v', quality: 'q' });
  assert.match(sql, /'water-gauge:'\|\|s AND gd\.source_id='environment-pegel' AND gd\.basis='observed'/);
  assert.match(sql, /gd\.metric=m AND gd\.unit=u AND gr\.observed_at=t\s+AND gr\.value=v AND gr\.quality=q/);
  assert.match(sql, /NOT ge\.is_hidden AND ge\.metadata->>'legacy_deleted' IS DISTINCT FROM 'true'/);
  assert.match(sql, /\(b='unknown'\s+AND EXISTS/, 'Only unknown-basis projections are gauge copies');
  assert.match(sql, /'lora:gateway:'\|\|substr\(s,8\)/);
  assert.match(sql, /s LIKE 'osem-%'/);
  for (const query of [ROWS, CORE_ROWS]) assert.equal(query.match(/'water-gauge:'\|\|/g).length, query === ROWS ? 2 : 1);
});
