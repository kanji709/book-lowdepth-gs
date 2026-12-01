"""打印段落的全部文字（含公式 OMML 文本）：python3 tools/omml.py 起 止"""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx_dir import pack  # noqa: E402
import docx  # noqa: E402

NS = dict(m="http://schemas.openxmlformats.org/officeDocument/2006/math",
          w="http://schemas.openxmlformats.org/wordprocessingml/2006/main")
fd, path = tempfile.mkstemp(suffix=".docx"); os.close(fd)
pack("manuscript", path)
d = docx.Document(path)
a, b = int(sys.argv[1]), int(sys.argv[2])
for n in range(a, b + 1):
    p = d.paragraphs[n]._p
    print(n, "".join(docx.oxml.xmlchemy.etree.ElementBase.xpath(p, ".//w:t/text()|.//m:t/text()", namespaces=NS)))
os.remove(path)
