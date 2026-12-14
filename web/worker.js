// Read only the slices requested by the PAK parser, even for multi-GB archives.
const runtime = 'https://cdn.jsdelivr.net/pyodide/v0.28.3/full/';
let ready, serial = 0;
async function init() {
  importScripts(runtime + 'pyodide.js');
  const py = await loadPyodide({indexURL:runtime});
  const modules = ['PakKit','PropertyTags','collision_core','collision_simplify','collision_union','part_state','mesh_fill','web/reader'];
  await Promise.all(modules.map(async name => {
    const response = await fetch('../' + name + '.py');
    if (!response.ok) throw Error('Could not load ' + name);
    py.FS.writeFile(name.split('/').pop()+'.py', await response.text());
  }));
  py.runPython('from reader import run, json');
  return py;
}
onmessage = async ({data:{action, data}}) => {
  try {
    const py = await (ready ||= init().catch(error => {ready=null; throw error}));
    if (action === 'index') {
      const dir = '/game' + serial++;
      py.FS.mkdir(dir);
      const blobs = data.files.map((file,i) => ({name:i+'.pak',data:file}));
      py.FS.mount(py.FS.filesystems.WORKERFS, {blobs}, dir);
      data = {paths:blobs.map(b=>dir+'/'+b.name)};
    }
    if (['merge','fill'].includes(action)) await py.loadPackage('numpy');
    py.globals.set('payload',JSON.stringify([action,data]));
    const result = JSON.parse(py.runPython('json.dumps(run(*json.loads(payload)),allow_nan=False)'));
    if (action === 'export') {
      result.bytes=py.FS.readFile('/patch.pak');
      py.FS.unlink('/patch.pak');
    }
    postMessage({result},result.bytes?[result.bytes.buffer]:[]);
  } catch(error) {
    console.error(error);
    postMessage({error:error.message.split('\n').filter(Boolean).at(-1)});
  }
};
