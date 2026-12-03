import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import test from 'node:test';

const builder = fileURLToPath(new URL('../../scripts/build.mjs', import.meta.url));

test('an isolated frontend build writes its own assets without replacing existing files', async () => {
  const output = await mkdtemp(join(tmpdir(), 'meridian-build-test-'));
  try {
    const marker = join(output, 'existing.txt');
    await writeFile(marker, 'keep');
    const blocked = spawnSync(process.execPath, [builder, output], { encoding: 'utf8' });
    assert.notEqual(blocked.status, 0);
    assert.match(blocked.stderr, /Build output directory must be empty/);
    assert.equal(await readFile(marker, 'utf8'), 'keep');

    await rm(marker);
    const built = spawnSync(process.execPath, [builder, output], { encoding: 'utf8' });
    assert.equal(built.status, 0, built.stderr);
    assert.match(await readFile(join(output, 'index.html'), 'utf8'), /src\/renders\.js/);
    assert.match(await readFile(join(output, 'src', 'renders.js'), 'utf8'), /window\.__MERIDIAN_RENDERS/);
  } finally {
    await rm(output, { recursive: true, force: true });
  }
});
