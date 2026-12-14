"""Optional arithmetic for the Doctor rubric. Eight ordered triples, no files."""
import re
import sys

def percent(p, n):
    return str((200*p+n)//(2*n)) if n else "unscored"

def main(args):
    if len(args)!=8 or any(not re.fullmatch(r"[PF?]{3}",v) for v in args):
        print("Supply eight P/F/? triples in H T C S M A N D order.")
        return 2
    good=known=rows=0
    for label,row in zip("HTCSMAND",args):
        p=row.count("P")
        n=3-row.count("?")
        good+=p
        known+=n
        rows+=int(n>0)
        print(label, row, percent(p,n), f"({p}/{n})")
    result=percent(good,known) if known>=12 and rows>=4 else "withheld"
    print("Overall",result,f"({good}/{known}), coverage {known}/24",
          "provisional" if result!="withheld" and known<24 else "")
    return 0

if __name__=="__main__":
    sys.exit(main(sys.argv[1:]))
