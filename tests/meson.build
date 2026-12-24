fs = import('fs')
python = import('python').find_installation('python3')

env = environment()
env.prepend('PYTHONPATH', meson.current_source_dir())
env.prepend('PYTHONPATH', meson.project_source_root())

foreach f : files(
  'panapidas/request/test_curl_operations.py',
)
  test(fs.stem(fs.name(f)), python,
       args: [f],
       workdir: meson.current_source_dir(),
       env: env)
endforeach