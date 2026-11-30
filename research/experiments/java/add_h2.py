"""Adds the H2 test dependency to a pom.xml of the temporary backend copy (used by run_java.sh)."""
import sys

path = sys.argv[1]
text = open(path, encoding="utf-8").read()
if "com.h2database" not in text:
    at = text.rindex("</dependencies>")
    dependency = ("<dependency><groupId>com.h2database</groupId><artifactId>h2</artifactId>"
                  "<scope>test</scope></dependency>\n    ")
    open(path, "w", encoding="utf-8").write(text[:at] + dependency + text[at:])
