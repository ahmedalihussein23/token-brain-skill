# Selection and estimate model

Files are scored from query-term matches in their relative path and text content, with path matches weighted more heavily and file count capped. Candidate contents are not copied into the report. Selection is greedy by score then smaller estimated size until the explicit budget is exhausted.

Each text file's budget cost is `ceil(character_count / 4)`. This is a rough planning unit only: tokenizers vary by model, language, source style, and encoding. It is not a token-count API and cannot substantiate savings. The built-in exclusions skip `.git`, dependency/build caches, `private`, `datasets`, common `.env`/credential/key names, symlinks, files above 256 KiB, and binary-looking files. Review project-specific `.gitignore` and privacy rules yourself; they are not parsed.
