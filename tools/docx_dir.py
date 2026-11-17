"""在 docx 文件和解压目录之间转换。
用法:
  python3 tools/docx_dir.py unpack 书稿.docx manuscript/   # docx -> 目录(会先清空目录)
  python3 tools/docx_dir.py pack   manuscript/ 输出.docx    # 目录 -> docx
"""
import os, shutil, sys, zipfile

def unpack(docx, d):
    if os.path.isdir(d):
        shutil.rmtree(d)
    with zipfile.ZipFile(docx) as z:
        z.extractall(d)

def pack(d, docx):
    names = []
    for root, _, files in os.walk(d):
        for f in files:
            p = os.path.join(root, f)
            names.append(os.path.relpath(p, d).replace(os.sep, "/"))
    names.sort(key=lambda n: (n != "[Content_Types].xml", n))
    tmp = docx + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for n in names:
            z.write(os.path.join(d, n), n)
    os.replace(tmp, docx)

if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in ("pack", "unpack"):
        sys.exit(__doc__)
    (unpack if sys.argv[1] == "unpack" else pack)(sys.argv[2], sys.argv[3])
