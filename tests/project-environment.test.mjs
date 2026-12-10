import assert from 'node:assert/strict';
import test from 'node:test';
import { ProjectEnvironment } from '../src/project-environment.mjs';
import { redactText } from '../src/runtime/StudioDebug.js';

test('stores project environment overrides in memory and keeps secret values out of state', () => {
  const environment = new ProjectEnvironment();
  const update = (project, change) => environment.update(project, { action: 'save', secret: false, ...change });
  update('a', { name: 'HA_RELAY_ORIGIN', value: 'wss://relay.invalid' });
  update('a', { name: 'HA_RELAY_ENROLLMENT_KEY', value: 'test-secret', secret: true });
  update('b', { name: 'HA_RELAY_ORIGIN', value: 'a different project' });
  assert.deepEqual(environment.values('b'), { HA_RELAY_ORIGIN: 'a different project' });
  assert.deepEqual(environment.entries('a'), [
    { name: 'HA_RELAY_ORIGIN', value: 'wss://relay.invalid', secret: false, isSet: true },
    { name: 'HA_RELAY_ENROLLMENT_KEY', secret: true, isSet: true },
  ]);
  assert.deepEqual(environment.secretValues('b'), []);
  update('a', { originalName: 'HA_RELAY_ENROLLMENT_KEY', name: 'RENAMED_KEY', secret: true });
  assert.equal(environment.values('a').RENAMED_KEY, 'test-secret');
  assert.throws(() => update('a', { originalName: 'RENAMED_KEY', name: 'RENAMED_KEY' }));
  update('a', { originalName: 'RENAMED_KEY', name: 'RENAMED_KEY', value: 'abc', secret: true });
  assert.equal(redactText('test-secret and abc', environment.secrets), '[REDACTED] and [REDACTED]');
  environment.update('a', { action: 'remove', originalName: 'RENAMED_KEY' });
  assert.ok(!Object.hasOwn(environment.values('a'), 'RENAMED_KEY'));
  environment.clear();
  assert.deepEqual(environment.entries('a'), []);
  assert.deepEqual(environment.entries('b'), []);
  assert.deepEqual(environment.secrets, []);
});

test('rejects managed names, duplicates and environment file delimiters', () => {
  const environment = new ProjectEnvironment();
  const save = (name, value) => environment.update('app', { action: 'save', name, value, secret: false });
  assert.throws(() => save('BOT_TOKEN', 'replacement'));
  assert.throws(() => save('STUDIO_WEBAPP_URL', 'replacement'));
  assert.throws(() => save('bad name', 'value'));
  assert.throws(() => save('MY_ENV', 'first\nsecond'));
  save('MY_ENV', '');
  assert.throws(() => save('MY_ENV', 'duplicate'));
  assert.equal(environment.values('app').MY_ENV, '');
});
