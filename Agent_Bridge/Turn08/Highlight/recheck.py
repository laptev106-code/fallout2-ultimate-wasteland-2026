from build import *
S0=S/'checks';assert S0.resolve()==S0;S0.mkdir(exist_ok=True)
current=G/'mods/qa_phase4_input.dat'
live=pin(current,'d84c441289b8219960663d310a34fc6e4d83c45879bbe7812efe0d67736e22cb')
hot=ea.extract_dat2_file(ea.read_dat2_directory(current)[r'scripts\gl_highlighting.int'])
assert sha(hot)=='c36b3ade76362b2b8edb5677edf73bbe7ec044346d6fc712dfacfdf8f7b38e74'
hdref=pin(H/'mods/rpu_russian_uncensored.dat/scripts/gl_highlighting.int','986a988269ab6f3a163c1dc695fe0578c93dcf3d4ccbb4f3f0d751e77a3038d6')
output(S0/'fix181_reference.int',hot);output(S0/'hd_reference.int',hdref)
source=pin(P/'tools/gl_highlighting.ssl','feb030f92c32fd614c6edd66052b542fea5452a7cbc61469897178f050714de7')
def testcompile(name,sb,expect):
 f=S/'tools'/(name+'.ssl');out=S/'tools'/(name+'.int')
 output(f,sb)
 if out.exists():actual=out.read_bytes()
 else:actual=compile_as(f,out)
 assert actual==expect,(sha(actual),sha(expect))
 print('Rebuild',name,len(actual),sha(actual))
testcompile('original',source,hot)
testcompile('rebuilt',(S/'tools/gl_highlighting.ssl').read_bytes(),(S/'tools/gl_highlighting.int').read_bytes())
r=subprocess.run([sys.executable,'-B',str(S/'verify.py')],capture_output=True,check=False)
if r.returncode:
 print(r.stderr.decode('utf8',errors='ignore'));r.check_returncode()
data=json.loads(r.stdout)
output(S0/'results.json',(json.dumps(data,indent=2)+'\n').encode())
print('Results',sha((S0/'results.json').read_bytes()),'test',sha((S/'verify.py').read_bytes()))
print(data['all_branches_cfg'],data['stack_metrics'],data['candidate'])
