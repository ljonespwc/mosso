from pathlib import Path
import subprocess,concurrent.futures
base=Path(__file__).resolve().parent
src=base/'bmc'
names='text2braille brlsym music ast numbers key_signature time_signature partial_voice_sign simile tuplet_start measure score value_disambiguation value_disambiguator lilypond'.split()
build=base/'objects';build.mkdir(exist_ok=True)
flags=['clang++','-std=c++14','-isystem','/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk/usr/include/c++/v1','-O1','-w','-DBOOST_BIND_GLOBAL_PLACEHOLDERS','-I'+str(base/'boost_1_85_0'),'-I'+str(src),'-I'+str(src/'include')]
def one(name):
  inp=src/'lib'/(name+'.cpp') if name!='decode' else base/'decode.cpp'
  out=build/(name+'.o')
  if out.exists() and out.stat().st_mtime>inp.stat().st_mtime:return 0
  p=subprocess.run(flags+['-c',str(inp),'-o',str(out)],capture_output=True,text=True)
  (build/(name+'.log')).write_text(p.stdout+p.stderr)
  print(name,p.returncode,flush=True)
  if p.returncode: print(p.stderr[:2000],flush=True)
  return p.returncode
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool: codes=list(pool.map(one,names+['decode']))
if not any(codes):subprocess.run(['clang++']+[str(build/(x+'.o')) for x in names+['decode']]+['-o',str(base/'bmc-decode')],check=True)
