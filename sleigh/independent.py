"""Independent C++ verifier transport (CSV/JSON validation remains in Python)."""
import subprocess
from .core import verify

def verify_cpp(p,program,binary):
    expected=verify(p,program)
    lines=[f"{p['registers']} {p['value_limit']} {len(p['starting_values'])}", ' '.join(map(str,p['starting_values'])),str(len(p['targets'])),' '.join(map(str,p['targets'])),str(len(program))]
    lines.extend(' '.join(map(str,inst)) for inst in program)
    result=subprocess.run([str(binary)],input='\n'.join(lines)+'\n',text=True,capture_output=True,check=True)
    assert int(result.stdout)==expected
    return expected
