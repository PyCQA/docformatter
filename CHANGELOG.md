# Changelog

## [v1.8.1](https://github.com/PyCQA/docformatter/tree/v1.8.1) (2027-01-02)

[Full Changelog](https://github.com/PyCQA/docformatter/compare/v1.8.0...v1.8.1)

**Bug Fixes**

- fix: keep tab indentation when splitting a summary [\#475](https://github.com/PyCQA/docformatter/pull/475) (Aryan Katiyar)
- fix: report undecodable configuration files as argument errors [\#533](https://github.com/PyCQA/docformatter/pull/533) (James Durup)
- fix: do not join code to a sentence moved from the summary [\#532](https://github.com/PyCQA/docformatter/pull/532) (Fayaz Noor)
- fix: do not fail on a list with one item after a sentence [\#531](https://github.com/PyCQA/docformatter/pull/531) (Fayaz Noor)
- fix: keep the indentation of code after a sentence moved from the summary [\#530](https://github.com/PyCQA/docformatter/pull/530) (Fayaz Noor)
- fix: do not join the rows of a reST simple table [\#529](https://github.com/PyCQA/docformatter/pull/529) (Fayaz Noor)
- fix: leave fields that do not match the selected style alone [\#528](https://github.com/PyCQA/docformatter/pull/528) (Doyle Rowland)
- fix: keep a return type on its own line above the description [\#522](https://github.com/PyCQA/docformatter/pull/522) (ROHITH SARAVANAN)
- fix: do not join indented lines with the line above them [\#519](https://github.com/PyCQA/docformatter/pull/519) (Himavanth-Karpurapu)
- fix: do not join a list to the sentence before it [\#518](https://github.com/PyCQA/docformatter/pull/518) (Fayaz Noor)
- fix: do not join the lines of a Markdown code block [\#517](https://github.com/PyCQA/docformatter/pull/517) (Fayaz Noor)
- fix: do not break links when wrapping text [\#516](https://github.com/PyCQA/docformatter/pull/516) (Fayaz Noor)
- fix: wrap the text after a URL without extra spaces [\#500](https://github.com/PyCQA/docformatter/pull/500) (Manoj Gowda)
- fix: do not end a wrapped summary line with a colon [\#487](https://github.com/PyCQA/docformatter/pull/487) (Kartik Chilkoti)
- fix: keep triple quotes together when wrapping a summary [\#514](https://github.com/PyCQA/docformatter/pull/514) (MumuTW)

**Maintenance**

- docs: include the input file in --config examples [\#438](https://github.com/PyCQA/docformatter/pull/438) (Yushuo Sun)
- chore: update supported python versions [\#535](https://github.com/PyCQA/docformatter/pull/535) (Doyle Rowland)
- chore: update dependency versions [\#534](https://github.com/PyCQA/docformatter/pull/534) (Doyle Rowland)
- test: mark tests with the requirements they verify [\#527](https://github.com/PyCQA/docformatter/pull/527) (Doyle Rowland)
- docs: reconcile the requirements with merged pull requests [\#526](https://github.com/PyCQA/docformatter/pull/526) (Doyle Rowland)
- ci: keep a release pull request up to date automatically [\#524](https://github.com/PyCQA/docformatter/pull/524) (Doyle Rowland)
- ci: update dependencies monthly with Dependabot [\#523](https://github.com/PyCQA/docformatter/pull/523) (Doyle Rowland)
- ci: label pull requests and keep issue urgency up to date [\#521](https://github.com/PyCQA/docformatter/pull/521) (Doyle Rowland)
- ci: upload releases to PyPI from the release workflow [\#520](https://github.com/PyCQA/docformatter/pull/520) (Doyle Rowland)
- test: isolate configuration files with pytest tmp\_path [\#515](https://github.com/PyCQA/docformatter/pull/515) (laoyuansu)

## [v1.8.0](https://github.com/PyCQA/docformatter/tree/v1.8.0) (2026-12-31)

[Full Changelog](https://github.com/PyCQA/docformatter/compare/v1.7.8...v1.8.0)

**Features**

- feat: add --break-on-hyphens and --break-long-words options [\#452](https://github.com/PyCQA/docformatter/pull/452) (Muhammad Abdullah Butt)
- feat: add --preserve-description-line-breaks option to keep existing line breaks when wrapping [\#445](https://github.com/PyCQA/docformatter/pull/445) (神秘的man)
- feat: add --preserve-module-docstrings option to leave module docstrings unformatted [\#428](https://github.com/PyCQA/docformatter/pull/428) (神秘的man)
- feat: discover .docformatter.toml for tool-specific settings [\#422](https://github.com/PyCQA/docformatter/pull/422) (Yushuo Sun)

**Bug Fixes**

- fix: keep a final double quote apart from the closing quotes [\#510](https://github.com/PyCQA/docformatter/pull/510) (menttii)
- fix: do not join the lines of an indented block [\#509](https://github.com/PyCQA/docformatter/pull/509) (Himavanth-Karpurapu)
- fix: omit pre-summary space when a newline follows opening quotes [\#508](https://github.com/PyCQA/docformatter/pull/508) (migiii_)
- fix: do not join the rows of a reST grid table [\#506](https://github.com/PyCQA/docformatter/pull/506) (Fayaz Noor)
- fix: keep docstrings that start with a section header [\#505](https://github.com/PyCQA/docformatter/pull/505) (Fayaz Noor)
- fix: format docstrings on annotated fields without defaults [\#504](https://github.com/PyCQA/docformatter/pull/504) (zzylos)
- fix: do not drop text after an indented long first word [\#503](https://github.com/PyCQA/docformatter/pull/503) (Conor Bronsdon)
- fix: report non-table TOML sections as configuration errors [\#502](https://github.com/PyCQA/docformatter/pull/502) (Vamshi Yadav)
- fix: honor file paths in recursive exclusions [\#501](https://github.com/PyCQA/docformatter/pull/501) (ZENG,ZHEN-YANG)
- fix: keep blank lines before docstrings skipped by range filters [\#499](https://github.com/PyCQA/docformatter/pull/499) (Yetian Yang)
- fix: do not join the lines of a reST line block [\#496](https://github.com/PyCQA/docformatter/pull/496) (noble)
- Fix --check for standard input [\#494](https://github.com/PyCQA/docformatter/pull/494) (Adam Beneš)
- fix: report missing input paths alongside valid Python files [\#493](https://github.com/PyCQA/docformatter/pull/493) (Honorllq)
- fix: end the summary at a field list [\#492](https://github.com/PyCQA/docformatter/pull/492) (Ayesha Shafique)
- fix: recognize NumPy Attributes and Methods section headers [\#491](https://github.com/PyCQA/docformatter/pull/491) (Shashank Yadav)
- fix: end the summary at a doctest [\#489](https://github.com/PyCQA/docformatter/pull/489) (Mikeyp170)
- fix: indent the wrapped lines of module docstring fields [\#484](https://github.com/PyCQA/docformatter/pull/484) (Sadiq Khan)
- fix: do not add a space between strings on Python 3.12.3 [\#483](https://github.com/PyCQA/docformatter/pull/483) (Sadiq Khan)
- fix: do not split :file: roles and words like profile:read as links [\#482](https://github.com/PyCQA/docformatter/pull/482) (juno-kyojin)
- fix: keep section titles that contain punctuation [\#481](https://github.com/PyCQA/docformatter/pull/481) (123yoshi)
- fix: keep the blank line before nested definitions for any indentation [\#476](https://github.com/PyCQA/docformatter/pull/476) (Aryan Katiyar)
- fix: keep quoted text before a wrapped URL [\#480](https://github.com/PyCQA/docformatter/pull/480) (I'am)
- fix: wrap sentences moved from the summary to the description [\#478](https://github.com/PyCQA/docformatter/pull/478) (tathankochi)
- fix: keep the space in link text wrapped over two lines [\#477](https://github.com/PyCQA/docformatter/pull/477) (S7GMA)
- fix: end the summary at a Google section header [\#474](https://github.com/PyCQA/docformatter/pull/474) (Rustam (Russ) Mukhtarov)
- fix: do not take docstring text for a nested definition [\#470](https://github.com/PyCQA/docformatter/pull/470) (S7GMA)
- fix: do not split the summary in the middle of a sentence [\#473](https://github.com/PyCQA/docformatter/pull/473) (tathankochi)
- fix: do not join list items that use other reST markers [\#469](https://github.com/PyCQA/docformatter/pull/469) (AdamT77)
- fix: wrap text with repeated spaces the same way on every run [\#465](https://github.com/PyCQA/docformatter/pull/465) (S7GMA)
- fix: use --rest-section-adorns to find section headers [\#464](https://github.com/PyCQA/docformatter/pull/464) (Alejandro Gonzalez-Anleo Alonso)
- fix: recognize all Google section names [\#463](https://github.com/PyCQA/docformatter/pull/463) (mdemrc)
- fix: keep nested entries and paragraphs in Google sections [\#462](https://github.com/PyCQA/docformatter/pull/462) (mdemrc)
- fix: keep the body of a field that starts after a blank line [\#461](https://github.com/PyCQA/docformatter/pull/461) (mdemrc)
- fix: accept literal percent signs in all INI options [\#459](https://github.com/PyCQA/docformatter/pull/459) (Shashank Yadav)
- fix: reject missing configuration files before formatting [\#457](https://github.com/PyCQA/docformatter/pull/457) (anticipate218)
- fix: do not split a bare URL scheme onto its own line [\#455](https://github.com/PyCQA/docformatter/pull/455) (Karim Masmoudi)
- fix: accept literal percent signs in INI list options [\#454](https://github.com/PyCQA/docformatter/pull/454) (Yoshihito Shinnaka)
- fix: do not indent a paragraph that follows two blank lines [\#453](https://github.com/PyCQA/docformatter/pull/453) (Muhammad Abdullah Butt)
- fix: only read a whole adornment line as a reST section underline [\#451](https://github.com/PyCQA/docformatter/pull/451) (Ahmed Haidar)
- Fix leading space on prose after a wrapped URL before fields [\#449](https://github.com/PyCQA/docformatter/pull/449) (Arav-Bhandari)
- fix: report a missing --config path as a command line error [\#448](https://github.com/PyCQA/docformatter/pull/448) (Andy Zhang)
- fix: remove each blank line before a docstring only once [\#447](https://github.com/PyCQA/docformatter/pull/447) (mdemrc)
- fix: keep every line of a backslash continuation [\#446](https://github.com/PyCQA/docformatter/pull/446) (mdemrc)
- fix: report non-integer wrap and tab-width values in config files [\#443](https://github.com/PyCQA/docformatter/pull/443) (Shashank Yadav)
- fix: split a summary that runs over several lines on the first run [\#441](https://github.com/PyCQA/docformatter/pull/441) (Afshaar Ahmed)
- fix: escape unencodable characters when printing the diff [\#440](https://github.com/PyCQA/docformatter/pull/440) (MinYi Xie)
- fix: format standard input when recursive is set in the config file [\#436](https://github.com/PyCQA/docformatter/pull/436) (Shashank Yadav)
- fix: read standard input with its declared encoding [\#433](https://github.com/PyCQA/docformatter/pull/433) (Chandan Kumar)
- fix: read range and docstring-length from INI configuration files as two ints [\#432](https://github.com/PyCQA/docformatter/pull/432) (Shashank Yadav)
- fix: format standard input that starts with a byte order mark [\#430](https://github.com/PyCQA/docformatter/pull/430) (Chandan Kumar)
- fix: split the summary on the first run when the second line starts a new sentence [\#425](https://github.com/PyCQA/docformatter/pull/425) (Chandan Kumar)
- fix: format standard input when in-place is set in the config file [\#427](https://github.com/PyCQA/docformatter/pull/427) (Shashank Yadav)
- fix: stop the help check at the -- end-of-options marker [\#424](https://github.com/PyCQA/docformatter/pull/424) (Shashank Yadav)
- fix: keep blank lines after docstrings skipped by --docstring-length [\#421](https://github.com/PyCQA/docformatter/pull/421) (Roman Claudiu (ClaW))
- fix: capitalize single-word summaries [\#419](https://github.com/PyCQA/docformatter/pull/419) (Anubhav Lal)
- fix: Docformatter not formatting multi-line format of docstring [\#418](https://github.com/PyCQA/docformatter/pull/418) (神秘的man)
- fix: keep blank lines between definitions after many docstrings [\#415](https://github.com/PyCQA/docformatter/pull/415) (0z5a)
- Fix list options loaded from configuration files [\#411](https://github.com/PyCQA/docformatter/pull/411) (SU, Yanyu)
- fix: keep tab-width compensation local to each docstring [\#409](https://github.com/PyCQA/docformatter/pull/409) (Giorgio Maria Federico Birnthaler)
- fix: preserve escaped newlines inside ordinary strings [\#407](https://github.com/PyCQA/docformatter/pull/407) (Giorgio Maria Federico Birnthaler)
- fix: preserve runtime string expressions [\#406](https://github.com/PyCQA/docformatter/pull/406) (Giorgio Maria Federico Birnthaler)
- fix: preserve paragraph breaks after multi-sentence summaries [\#405](https://github.com/PyCQA/docformatter/pull/405) (Giorgio Maria Federico Birnthaler)
- fix: honor both --config argument spellings [\#402](https://github.com/PyCQA/docformatter/pull/402) (Giorgio Maria Federico Birnthaler)
- fix: preserve custom reST field markers and link-body spacing [\#396](https://github.com/PyCQA/docformatter/pull/396) (joo00der)
- fix: preserve Click no-wrap paragraphs [\#395](https://github.com/PyCQA/docformatter/pull/395) (joo00der)
- Fix hyperlink target detection in URL wrapping [\#394](https://github.com/PyCQA/docformatter/pull/394) (점[dot])
- fix: keep blank line after nested def/class with one-line docstring [\#393](https://github.com/PyCQA/docformatter/pull/393) (WolfGanG)
- fix: do not repeat a line that opens a multiline string after a wrapped docstring [\#387](https://github.com/PyCQA/docformatter/pull/387) (Jamal Ali)
- fix: detect Python source encoding with tokenize [\#386](https://github.com/PyCQA/docformatter/pull/386) (ANSHUL SINGH)
- fix: keep two blank lines after attribute docstring before def/class [\#384](https://github.com/PyCQA/docformatter/pull/384) (koshiro)
- fix: preserve the indentation characters of the original code [\#380](https://github.com/PyCQA/docformatter/pull/380) (kelly)
- fix: do not shift a backslash continuation line onto the previous row [\#378](https://github.com/PyCQA/docformatter/pull/378) (ANSHUL SINGH)
- fix: do not crash on multi-line f-strings in parentheses before Python 3.12 [\#376](https://github.com/PyCQA/docformatter/pull/376) (M001N)
- fix: say when a config file is skipped for lack of TOML support (#268) [\#374](https://github.com/PyCQA/docformatter/pull/374) (Yuriy Tumanov)
- fix: read rest-section-adorns from the configuration file [\#373](https://github.com/PyCQA/docformatter/pull/373) (Yuriy Tumanov)
- fix: do not treat async with as a nested definition [\#372](https://github.com/PyCQA/docformatter/pull/372) (Kothapalli Johnvaraprasad)
- fix: do not add a line continuation to a file without a trailing newline [\#369](https://github.com/PyCQA/docformatter/pull/369) (Eljees)
- fix: keep two blank lines between a module docstring and a following definition [\#370](https://github.com/PyCQA/docformatter/pull/370) (Eljees)
- fix: guard TOML config read when tomli/tomllib is unavailable [\#371](https://github.com/PyCQA/docformatter/pull/371) (fudian)
- fix: return exit code 0 when no Python files are found [\#361](https://github.com/PyCQA/docformatter/pull/361) (Sanjay Santhanam)
- fix: do not emit stray newline tokens before a trailing comment [\#362](https://github.com/PyCQA/docformatter/pull/362) (Sanjay Santhanam)
- fix: do not split summary on a period inside an inline literal [\#363](https://github.com/PyCQA/docformatter/pull/363) (Sanjay Santhanam)
- fix: do not treat a bracketed string literal as an attribute docstring [\#364](https://github.com/PyCQA/docformatter/pull/364) (Sanjay Santhanam)
- fix: do not treat blank lines with trailing whitespace as line continuations [\#360](https://github.com/PyCQA/docformatter/pull/360) (Apoorv Darshan)

**Maintenance**

- test: check that triple-quoted strings in parentheses are not treated as docstrings [\#375](https://github.com/PyCQA/docformatter/pull/375) (M001N)
- chore: simplify release process [\#512](https://github.com/PyCQA/docformatter/pull/512) (Doyle Rowland)
- docs: add the missing --diff option to the usage guide [\#511](https://github.com/PyCQA/docformatter/pull/511) (Yang)
- test: exercise docstring formatting with real CRLF line endings [\#507](https://github.com/PyCQA/docformatter/pull/507) (过冰客)
- test: run CLI tests with the pytest interpreter on Windows and Unix [\#495](https://github.com/PyCQA/docformatter/pull/495) (过冰客)
- Test wrapping inline literals in docstring descriptions [\#488](https://github.com/PyCQA/docformatter/pull/488) (Sangram More)
- docs: clarify where --blank adds a blank line [\#456](https://github.com/PyCQA/docformatter/pull/456) (Devansh)
- chore: update dependencies to latest versions (Doyle Rowland)
- docs: fix the --tab-width flag name in the usage help [\#434](https://github.com/PyCQA/docformatter/pull/434) (Bob)
- ci: run each matrix leg on its own interpreter [\#403](https://github.com/PyCQA/docformatter/pull/403) (Giorgio Maria Federico Birnthaler)
- Chore/update GitHub workflows [\#391](https://github.com/PyCQA/docformatter/pull/391) (Doyle Rowland)
- chore: update GitHub workflow files with latest version of actions [\#388](https://github.com/PyCQA/docformatter/pull/388) (Doyle Rowland)
- chore: restore a green pre-commit run [\#382](https://github.com/PyCQA/docformatter/pull/382) (Yuriy Tumanov)

**Other Changes**

- Keep two blank lines after attribute docstrings before decorated or async definitions [\#479](https://github.com/PyCQA/docformatter/pull/479) (goddaehee)
- keep url words whole [\#486](https://github.com/PyCQA/docformatter/pull/486) (sol)
- Remove blank lines before docstrings consistently on CRLF input [\#485](https://github.com/PyCQA/docformatter/pull/485) (Devansh Shah)
- format docstrings with equals [\#472](https://github.com/PyCQA/docformatter/pull/472) (sol)
- Count CRLF blank lines after attribute docstrings [\#467](https://github.com/PyCQA/docformatter/pull/467) (goddaehee)
- Keep punctuation inside inline literals in one-line summaries [\#466](https://github.com/PyCQA/docformatter/pull/466) (Leo.chen)
- Report configuration parser errors through argparse [\#460](https://github.com/PyCQA/docformatter/pull/460) (Musaab1103)
- Do not treat an ellipsis as the end of a summary sentence [\#450](https://github.com/PyCQA/docformatter/pull/450) (Arav-Bhandari)
- Honor the explicit CLI output mode over the configured mode [\#417](https://github.com/PyCQA/docformatter/pull/417) (TIM ANDERSON)
- Do not walk into hidden directories in find\_py\_files() [\#398](https://github.com/PyCQA/docformatter/pull/398) (Andrii Makarenko)
- Do not stop path traversal at excluded directories and files [\#392](https://github.com/PyCQA/docformatter/pull/392) (Joao Azevedo)
- Wrap Google-style Args and Returns entries without flattening the section [\#381](https://github.com/PyCQA/docformatter/pull/381) (akul1809)

## [v1.7.8](https://github.com/PyCQA/docformatter/tree/v1.7.8) (2026-04-21)

[Full Changelog](https://github.com/PyCQA/docformatter/compare/v1.7.7...v1.7.8)

Bug Fixes

- fix: multi sentence summary [\#313](https://github.com/PyCQA/docformatter/pull/313) ([weibullguy](https://github.com/weibullguy))

**Merged pull requests:**

- chore\(deps-dev\): bump pygments from 2.19.2 to 2.20.0 [\#341](https://github.com/PyCQA/docformatter/pull/341) ([dependabot[bot]](https://github.com/apps/dependabot))
- chore\(deps-dev\): bump virtualenv from 20.32.0 to 20.36.1 [\#337](https://github.com/PyCQA/docformatter/pull/337) ([dependabot[bot]](https://github.com/apps/dependabot))
- chore\(deps-dev\): bump urllib3 from 2.5.0 to 2.6.3 [\#334](https://github.com/PyCQA/docformatter/pull/334) ([dependabot[bot]](https://github.com/apps/dependabot))
- chore: issue 288 [\#320](https://github.com/PyCQA/docformatter/pull/320) ([weibullguy](https://github.com/weibullguy))
- chore: updating dependency and tool versions [\#319](https://github.com/PyCQA/docformatter/pull/319) ([weibullguy](https://github.com/weibullguy))
- chore\(deps-dev\): bump urllib3 from 2.4.0 to 2.5.0 [\#317](https://github.com/PyCQA/docformatter/pull/317) ([dependabot[bot]](https://github.com/apps/dependabot))
- chore\(deps-dev\): bump requests from 2.32.3 to 2.32.4 [\#316](https://github.com/PyCQA/docformatter/pull/316) ([dependabot[bot]](https://github.com/apps/dependabot))

## [v1.7.7](https://github.com/PyCQA/docformatter/tree/v1.7.7) (2025-05-11)

[Full Changelog](https://github.com/PyCQA/docformatter/compare/v1.7.6...v1.7.7)

**Merged pull requests:**

- chore\(deps-dev\): bump black from 22.12.0 to 24.3.0 [\#311](https://github.com/PyCQA/docformatter/pull/311) ([dependabot[bot]](https://github.com/apps/dependabot))
- chore\(deps-dev\): bump jinja2 from 3.1.4 to 3.1.6 [\#310](https://github.com/PyCQA/docformatter/pull/310) ([dependabot[bot]](https://github.com/apps/dependabot))
- chore\(deps-dev\): bump requests from 2.31.0 to 2.32.2 [\#309](https://github.com/PyCQA/docformatter/pull/309) ([dependabot[bot]](https://github.com/apps/dependabot))
- chore\(deps-dev\): bump virtualenv from 20.21.1 to 20.26.6 [\#308](https://github.com/PyCQA/docformatter/pull/308) ([dependabot[bot]](https://github.com/apps/dependabot))
- chore\(deps-dev\): bump zipp from 3.15.0 to 3.19.1 [\#307](https://github.com/PyCQA/docformatter/pull/307) ([dependabot[bot]](https://github.com/apps/dependabot))
- chore\(deps-dev\): bump urllib3 from 2.0.7 to 2.2.2 [\#306](https://github.com/PyCQA/docformatter/pull/306) ([dependabot[bot]](https://github.com/apps/dependabot))

## [v1.7.6](https://github.com/PyCQA/docformatter/tree/v1.7.6) (2025-05-07)

[Full Changelog](https://github.com/PyCQA/docformatter/compare/v1.7.5...v1.7.6)

Features

- prefer new unittest.mock from the standard library [\#280](https://github.com/PyCQA/docformatter/pull/280) ([a-detiste](https://github.com/a-detiste))
- Handle abbreviation 'etc.' \(et cetera\) [\#273](https://github.com/PyCQA/docformatter/pull/273) ([knedlsepp](https://github.com/knedlsepp))

Bug Fixes

- Do not double-process urls [\#284](https://github.com/PyCQA/docformatter/pull/284) ([lilatomic](https://github.com/lilatomic))

**Merged pull requests:**

- Fix pre-commit syntax [\#266](https://github.com/PyCQA/docformatter/pull/266) ([jonashaag](https://github.com/jonashaag))
- Update version listed in documentation's Pre-Commit example [\#262](https://github.com/PyCQA/docformatter/pull/262) ([korverdev](https://github.com/korverdev))
- Add missing comma in requirements table [\#261](https://github.com/PyCQA/docformatter/pull/261) ([EFord36](https://github.com/EFord36))

## [v1.7.5](https://github.com/PyCQA/docformatter/tree/v1.7.5) (2023-07-12)

[Full Changelog](https://github.com/PyCQA/docformatter/compare/v1.7.4...v1.7.5)

Features

- fix: not recognizing `yield` as a sphinx field name [\#254](https://github.com/PyCQA/docformatter/pull/254) ([weibullguy](https://github.com/weibullguy))

## [v1.7.4](https://github.com/PyCQA/docformatter/tree/v1.7.4) (2023-07-10)

[Full Changelog](https://github.com/PyCQA/docformatter/compare/v1.7.3...v1.7.4)

Bug Fixes

- fix: summary with back ticks and sphinx field names with periods [\#248](https://github.com/PyCQA/docformatter/pull/248) ([weibullguy](https://github.com/weibullguy))

**Merged pull requests:**

- chore: update documentation link for metadata [\#247](https://github.com/PyCQA/docformatter/pull/247) ([icp1994](https://github.com/icp1994))
- test: split format tests into multiple files [\#246](https://github.com/PyCQA/docformatter/pull/246) ([weibullguy](https://github.com/weibullguy))

## [v1.7.3](https://github.com/PyCQA/docformatter/tree/v1.7.3) (2023-06-23)

[Full Changelog](https://github.com/PyCQA/docformatter/compare/v1.7.2...v1.7.3)

Bug Fixes

- fix: removing newline between Sphinx field lists [\#237](https://github.com/PyCQA/docformatter/pull/237) ([weibullguy](https://github.com/weibullguy))

**Merged pull requests:**

- chore: move changelog to tag workflow [\#233](https://github.com/PyCQA/docformatter/pull/233) ([weibullguy](https://github.com/weibullguy))

## [v1.7.2](https://github.com/PyCQA/docformatter/tree/v1.7.2) (2023-06-07)

[Full Changelog](https://github.com/PyCQA/docformatter/compare/v1.7.1...v1.7.2)

## [v1.7.1](https://github.com/PyCQA/docformatter/tree/v1.7.1) (2023-05-19)

[Full Changelog](https://github.com/PyCQA/docformatter/compare/v1.7.0...v1.7.1)

## [v1.7.0](https://github.com/PyCQA/docformatter/tree/v1.7.0) (2023-05-15)

[Full Changelog](https://github.com/PyCQA/docformatter/compare/v1.6.5...v1.7.0)

## [v1.6.5](https://github.com/PyCQA/docformatter/tree/v1.6.5) (2023-05-03)

[Full Changelog](https://github.com/PyCQA/docformatter/compare/v1.6.4...v1.6.5)

## [v1.6.4](https://github.com/PyCQA/docformatter/tree/v1.6.4) (2023-04-26)

[Full Changelog](https://github.com/PyCQA/docformatter/compare/v1.6.3...v1.6.4)

## [v1.6.3](https://github.com/PyCQA/docformatter/tree/v1.6.3) (2023-04-23)

[Full Changelog](https://github.com/PyCQA/docformatter/compare/v1.6.2...v1.6.3)

## [v1.6.2](https://github.com/PyCQA/docformatter/tree/v1.6.2) (2023-04-22)

[Full Changelog](https://github.com/PyCQA/docformatter/compare/v1.6.1...v1.6.2)

## [v1.6.1](https://github.com/PyCQA/docformatter/tree/v1.6.1) (2023-04-21)

[Full Changelog](https://github.com/PyCQA/docformatter/compare/v1.6.0...v1.6.1)

## [v1.6.0](https://github.com/PyCQA/docformatter/tree/v1.6.0) (2023-04-04)

[Full Changelog](https://github.com/PyCQA/docformatter/compare/v1.5.1...v1.6.0)

## [v1.5.1](https://github.com/PyCQA/docformatter/tree/v1.5.1) (2022-12-16)

[Full Changelog](https://github.com/PyCQA/docformatter/compare/v1.5.0...v1.5.1)

## [v1.5.0](https://github.com/PyCQA/docformatter/tree/v1.5.0) (2022-08-19)

[Full Changelog](https://github.com/PyCQA/docformatter/compare/v1.4...v1.5.0)

## [v1.4](https://github.com/PyCQA/docformatter/tree/v1.4) (2020-12-27)

[Full Changelog](https://github.com/PyCQA/docformatter/compare/v1.3.1...v1.4)
