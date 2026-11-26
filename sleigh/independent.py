"""Independent C++ verifier transport (CSV/JSON validation remains in Python)."""
import subprocess
from .core import verify,arithmetic

def verify_cpp(p,program,binary,trace=False):
    expected=verify(p,program)
    lines=[f"{p['registers']} {p['value_limit']} {len(p['starting_values'])}", ' '.join(map(str,p['starting_values'])),str(len(p['targets'])),' '.join(map(str,p['targets'])),str(len(program))]
    lines.extend(' '.join(map(str,inst)) for inst in program)
    result=subprocess.run([str(binary)]+(["--trace"] if trace else []),input='\n'.join(lines)+'\n',text=True,capture_output=True,check=True)
    assert int(result.stdout)==expected
    if trace:
        regs=list(p['starting_values'])+[None]*(p['registers']-len(p['starting_values']))
        expected_trace=[]
        for op,i,j,d in program:
            regs[d]=arithmetic(op,regs[i],regs[j],p['value_limit'])
            expected_trace.append(' '.join('-' if v is None else str(v) for v in regs))
        assert result.stderr.splitlines()==expected_trace, 'register trace mismatch'
    return expected
