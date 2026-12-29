// Runs the tests of a Retro Workbench project (retroworkbench.json, "tests") in a terminal, without VS Code.
// Reading the file, planning the runs and checking the screens is the workbench's own code; this only prints.
//
//   ../retro-workbench/extension/tools/node.sh tools/project_tests.js PROJECT_FOLDER [machine ...]
//
// Builds each machine, runs its tests in the kit's emulator (the machines side by side), and ends with 1 if one failed.
'use strict';
const fs = require('fs'), path = require('path');
const COURSE = path.resolve(__dirname, '..'), SRC = path.join(COURSE, '../retro-workbench/extension/src');
const lib = (name) => require(path.join(SRC, name));
if (!fs.existsSync(path.join(SRC, 'tests.js'))) {
  console.error('../retro-workbench 0.1.7 or newer is needed: tools/prepare.sh updates it');
  process.exit(2);
}
const kits = lib('kits'), project = lib('project'), tests = lib('tests'), { run } = lib('runner');

const [folder, ...only] = process.argv.slice(2);
if (!folder) { console.error('usage: project_tests.js PROJECT_FOLDER [machine ...]'); process.exit(2); }

// the kits beside the course folder: { machine: { dir, desc } }
const found = {};
for (const name of fs.readdirSync(path.join(COURSE, '..')).filter((n) => n.startsWith('development-kit-'))) {
  const dir = path.join(COURSE, '..', name), file = path.join(dir, 'retrokit.json');
  if (fs.existsSync(file)) { const desc = JSON.parse(fs.readFileSync(file, 'utf8')); found[desc.machine] = { dir, desc }; }
}

async function machine(m, all) {
  const out = [], say = (word, text) => out.push(`${m.machine.padEnd(12)} ${word.padEnd(5)} ${text}`);
  const kit = found[m.machine];
  if (!kit) { say('FAIL', 'no kit for this machine beside the course folder'); return { out, ok: false }; }
  const built = await run(m.build, m.dir);
  if (built.code) { say('FAIL', `does not build:\n${built.output.trim().split('\n').slice(-6).join('\n')}`); return { out, ok: false }; }
  let ok = true, shot = null;                                    // shot: the screen the tests without keys share
  const look = async (how) => {
    const text = path.join(kit.dir, 'build/shot.txt');
    fs.rmSync(text, { force: true });
    const r = await run(kits.fill(kit.desc.commands.shot, { file: m.program, ...how }), kit.dir);
    return r.code === 0 && fs.existsSync(text) ? fs.readFileSync(text, 'utf8') : null;
  };
  for (const t of tests.forMachine(all, m.machine)) {
    const plan = tests.plan(m.shot, t, !!kit.desc.shot?.shot_ms?.keys_add);
    let screen = null, result;
    if (plan?.error) result = { ok: false, text: plan.error };
    else {
      screen = plan ? await look(plan) : (shot ??= await look({ ms: m.shot.ms, keys: m.shot.keys }));
      result = tests.check(t, screen);
    }
    say(result.ok ? 'pass' : 'FAIL', t.name + (result.ok ? '' : `\n    ${result.text.replace(/\n/g, '\n    ')}`));
    if (!result.ok && screen) out.push(...screen.split('\n').map((l) => l.trimEnd()).filter(Boolean).map((l) => `    | ${l}`));
    ok = ok && result.ok;
  }
  return { out, ok };
}

(async () => {
  const p = project.readProject(path.resolve(folder));
  if (p.problems.length) { console.error(p.problems.join('\n')); process.exit(2); }
  const chosen = p.machines.filter((m) => !only.length || only.includes(m.machine));
  if (!chosen.length || !p.tests.length) { console.error(chosen.length ? 'the project has no tests' : 'no such machine in the project'); process.exit(2); }
  const results = await Promise.all(chosen.map((m) => machine(m, p.tests)));
  for (const r of results) console.log(r.out.join('\n'));
  process.exit(results.every((r) => r.ok) ? 0 : 1);
})();
