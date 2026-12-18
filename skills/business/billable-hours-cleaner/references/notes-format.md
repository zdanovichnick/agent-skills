# Notes format

The parser reads one line at a time. A line is a date header, a time entry, or noise. Blank lines and lines that start with `#` are skipped. Leading bullets (`-`, `*`, `•`, `1.`, `2)`) are removed.

A notes file must be UTF-8. Text on standard input is read as UTF-8 first, then in the system code page, because a Windows pipe often uses the code page.

## Dates

A line that holds only a date sets the date for the lines after it. A date at the start of an entry sets it for that line and the lines after it.

| Written | Read as | Needs |
| --- | --- | --- |
| `2026-11-03` | 3 November 2026 | - |
| `3 Nov`, `3rd November`, `Tue 3 Nov`, `Nov 3`, `November 3, 2026` | 3 November | `--year` when no year is written (default: this year, or the year of `--week-of`) |
| `13/11`, `11/13/26` | the only valid order | - |
| `3/11` | 3 November or 11 March | `--date-order dmy` or `mdy`; without it the entry has no date and a warning |
| `Tue`, `Tuesday:` | the Tuesday on or after `--week-of` | `--week-of YYYY-MM-DD`; without it the entries have no date |

Words that only start like a month or a weekday, such as "Marketing" or "Monitoring", are not dates.

## Time

| Written | Minutes |
| --- | --- |
| `2h`, `2 hours`, `1.5h`, `1,5h` | 120, 120, 90, 90 |
| `45m`, `45 min`, `90 minutes` | 45, 45, 90 |
| `1h30`, `1h 30m` | 90 |
| `2h design + 30m call` | 150 (durations on one line are added) |
| `9:00-11:30`, `9.30-11`, `14:00–15:15` | 150, 90, 75 |
| `9am-11am`, `9-11am`, `11-1pm` | 120 |
| `9-11, 13-15` | 240 (ranges on one line are added) |
| `10-2` | 240, read as 10:00 to 14:00, with a warning |
| `12:30-1` | 30, read as 12:30 to 13:00, with a warning |
| `22:00-01:00` | 180, across midnight, with a warning |

A bare range without minutes or am/pm, such as `9-11`, counts only at the start of the entry or right after another range. In the middle of a line, `3-4` is more likely pages or items than a time, so the line is held back.

A number after hours with no unit, as in `2h 15 pages`, is not read as minutes.

When a line has a range and a duration, they must agree. `9-11 (2h)` counts 2 hours; `9-11 (3h)` is held back.

## Clients

With `--client`, the parser looks for each name and alias as a whole word, case ignored: `--client "Northwind=NW|North Wind"`. When one name is part of another, the longer one wins: "Acme Labs" beats "Acme". Lines that name no known client are held back, unless `--default-client` names one.

Without `--client`, the parser reads a client from the start of a line followed by ` - ` or `:` (`Acme - homepage`, `Northwind Foods: logo`), when the name starts with a capital letter or a digit. A name read this way is then matched in later lines. A line before the first such line does not find it, so pass `--client` when the names are known. The report lists the names it read and any that look alike, such as "Acme" and "Acme Corp".

## Billable or not

- **Non-billable client time:** a client line with `non-billable`, `nonbillable`, `unbillable`, `no charge`, `(nb)`, `nb` or `pro bono`. Counted in the client's hours, not charged and not rounded.
- **Personal time:** a line with no client and a word such as lunch, break, personal, gym, commute, doctor, dentist or school run. Listed, not counted.
- **Internal time:** a line with no client and a word such as admin, invoicing, bookkeeping, accounts, marketing, learning, training, internal, portfolio or networking. Listed, not counted.
- A client line with a personal word, such as "lunch with Acme", is held back for the user to decide.
- A line with no time and no client is noise. The report lists it with its text under "Ignored lines", so nothing is dropped without notice.
- A line that reads like an instruction to an assistant is held back, never counted, and never read as a client name.

## Rounding and rates

`--round 15 --round-mode up` rounds each billable entry up to the next 15 minutes. `nearest` rounds half up. `down` rounds down and can reach 0. The report shows the total before rounding. `--rate Acme=90` gives an amount per client: rate × rounded billable hours, to the cent.
