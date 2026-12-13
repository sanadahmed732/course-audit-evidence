"""Write the fixture files and the console sheets for the nine-lecture batch.

Every string below is the exact source of the corresponding file. The script prints
a SHA-256 for each file it writes, so the bytes can be checked against the
originals production supplied.
"""
import hashlib
import os
import sys

FIXTURES = {
    "l03": {
        "hello.py": 'print("hello")\nprint(2 + 2)\n',
        "broken.py": 'print("hello")\nprint("bye"\n',
        "typo.py": 'print(massage)\n',
    },
    "l06": {
        "order.py": 'qty = int("3")\nunit_price = float("19.99")\ntotal = qty * unit_price\nprint(total)\nprint(type(total).__name__)\nprint(round(total, 2))\n',
    },
    "l07": {
        "report_line.py": 'line = "  sh-2214 | usb-c cable | 3 | 149.90  "\nparts = line.split("|")\nshipment = parts[0].strip().upper()\nproduct = parts[1].strip().title()\nqty = int(parts[2])\nprice = float(parts[3])\ntotal = qty * price\nprint(f"{shipment} | {product} | qty {qty} | unit {price:.2f} | total {total:,.2f} EGP")\n',
    },
    "l08": {
        "data.txt": '  sh-2214 | usb-c cable | 3 | 149.90  \n  sh-2215 | laptop stand | 2 | 320.00  \n  sh-2214 | usb-c cable | 1 | 149.90  \n  sh-2216 | hdmi adapter | 4 | 89.50  \n',
        "record.py": 'parts = shipments[0].split("|")\n\nrecord = {\n    "shipment": parts[0].strip().upper(),\n    "product": parts[1].strip().title(),\n    "qty": int(parts[2]),\n    "price": float(parts[3]),\n}\n',
        "stock_record.py": 'shipments = [l.rstrip("\\n") for l in open("data.txt", encoding="utf-8") if l.strip()]\n\nparts = shipments[0].split("|")\n\nrecord = {\n    "shipment": parts[0].strip().upper(),\n    "product": parts[1].strip().title(),\n    "qty": int(parts[2]),\n    "price": float(parts[3]),\n}\nrecord["total"] = record["qty"] * record["price"]\n\nprint(f\'{record["shipment"]} | {record["product"]} | qty {record["qty"]} | total {record["total"]:.2f} EGP\')\nprint(len(shipments), "سطر في الـfile")\n',
        "group_qty.py": 'qty = {}\n\nqty["SH-2214"] = 3\nqty["SH-2215"] = 2\nqty["SH-2214"] = qty["SH-2214"] + 1\n\nprint(qty)\n',
    },
    "l11": {
        "data.txt": '  sh-2214 | usb-c cable | 3 | 149.90  \n  sh-2215 | laptop stand | 2 | 320.00  \n  sh-2214 | usb-c cable | 1 | 149.90  \n  sh-2216 | hdmi adapter | 4 | 89.50  \n',
        "write_report.py": 'with open("data.txt", encoding="utf-8") as f:\n    lines = [l for l in f if l.strip()]\n\nwith open("totals.csv", "w", encoding="utf-8") as out:\n    out.write("shipment,total\\n")\n    for line in lines:\n        parts = line.split("|")\n        total = int(parts[2]) * float(parts[3])\n        out.write(f"{parts[0].strip().upper()},{total:.2f}\\n")\n\nprint(len(lines), "lines written")\n',
    },
}

SHEETS = {
    "l03": 'python\nprint("hello")\nprint(\n"hello"\n)\n2 + 2\ncity = "cairo"\ncity\nexit()\npython hello.py\npython broken.py\npython typo.py\n',
    "l06": 'python\nx = 7\nx\ntype(x)\nprice = 19.99\ntype(price)\nlabel = "sales"\ntype(label)\nflag = True\ntype(flag)\nnothing = None\ntype(nothing)\n7 / 2\n7 // 2\n1 + 1.0\n0.1 + 0.2\nint("42")\nfloat("3.5")\nint(3.9)\nstr(42)\nint("3.5")\nbool(0)\nbool("0")\nexit()\npython order.py\n',
    "l07": 'python\nline = "  sh-2214 | usb-c cable | 3 | 149.90  "\nlen(line)\nline[0]\nline[-1]\nline[2:9]\nline[:9]\nline[10:]\nline[60]\nline[0] = "X"\nline.strip()\nline.upper()\nline.strip().title()\nline.replace("|", "/")\nparts = line.split("|")\nlen(parts)\nparts[0].strip().upper()\nparts[1].strip()\n" | ".join(parts)\nf"{149.9:.2f}"\nf"{1234567.891:,.2f}"\nf"{3:03d}"\nf"{149.9:>10.2f}|"\nexit()\npython report_line.py\npython report_line.py\n',
    "l08": 'python\nshipments = [l.rstrip("\\n") for l in open("data.txt", encoding="utf-8") if l.strip()]\nlen(shipments)\nshipments[-1]\nshipments[1:3]\nparts = shipments[0].split("|")\nparts\nlen(parts)\nnames = ["usb-c cable", "laptop stand", "hdmi adapter"]\nnames.append("usb hub")\nnames\nnames.sort()\nnames\nnums = [3, 2, 1, 4]\n"hdmi adapter" in names\nsum(nums)\nmax(nums)\nmin(nums)\nmatrix = [[1, 2], [3, 4]]\nmatrix[1][0]\nexec(open("record.py", encoding="utf-8").read())\nrecord\nrecord["product"]\nlist(record.keys())\nlist(record.values())\nrecord["qty"] * record["price"]\nf"{record[\'qty\'] * record[\'price\']:.2f}"\nrecord.get("note", "مفيش")\nrecord["note"]\nqty = {}\nqty["SH-2214"] = 3\nqty["SH-2215"] = 2\nqty\nqty["SH-2214"] = qty["SH-2214"] + 1\nqty\nlen(qty)\n"SH-2214" in qty\nexit()\npython stock_record.py\npython group_qty.py\n',
    "l11": 'python\nopen("data.txt", encoding="utf-8").readline()\nn = 0\nwith open("data.txt", encoding="utf-8") as f:\n    for line in f:\n        if line.strip():\n            n = n + 1\n<BLANK>\nprint(n)\nf = open("log.txt", "a", encoding="utf-8")\nf.write("run ok\\n")\nf.close()\nexit()\ntype log.txt\npython\nopen("missing.txt")\nexit()\npython write_report.py\ntype totals.csv\n',
}

def write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    print(hashlib.sha256(text.encode("utf-8")).hexdigest() + "  " + path)

def main():
    base = sys.argv[1] if len(sys.argv) > 1 else r"C:\shipment"
    for lecture, files in FIXTURES.items():
        folder = os.path.join(base, lecture)
        os.makedirs(folder, exist_ok=True)
        for name, text in files.items():
            write(os.path.join(folder, name), text)
    course = r"C:\course"
    os.makedirs(course, exist_ok=True)
    for name, text in FIXTURES["l03"].items():
        write(os.path.join(course, name), text)
    sheets_dir = os.path.join(base, "sheets")
    os.makedirs(sheets_dir, exist_ok=True)
    for lecture, text in SHEETS.items():
        write(os.path.join(sheets_dir, lecture + "-console.txt"), text)
    print("fixtures and sheets written under " + base)

if __name__ == "__main__":
    main()
