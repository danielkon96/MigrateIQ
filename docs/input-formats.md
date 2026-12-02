# Supported synthetic CSV interchange profiles v1

UTF-8 (optional BOM), comma separator, English labels, maximum 1 MiB / 1,000 data records. Native workbooks are not supported. These explicit profiles require mapping a selected vendor export; they do not imply all vendor CSV variants work.

| Normalized | RVTools-compatible | Azure-Migrate-compatible |
|---|---|---|
| unique ID | VM | Machine ID |
| name | VM | Machine name |
| vCPU integer >0 | CPUs | Cores |
| RAM GiB >0 | Memory GiB | Memory GiB |
| storage GiB >=0 | Provisioned GiB | Disk GiB |
| OS | OS | Operating system |
| synthetic attestation | Synthetic | Synthetic |

Optional in both: `Application`, `SQL Version`, `CPU Avg %`, `Memory Avg %`. Utilization is a supplied average [0,100], not inferred p95. Blank values remain unknown; partial measurement leads to allocation-only sizing. No automatic MiB/GB conversion; convert into declared GiB upstream and retain that conversion in your evidence.

`Synthetic` must equal `true` for every row; only use generated fixtures. ID is case-insensitively unique; valid first row retained, later duplicates get an explicit disposition. Invalid numbers, missing fields, nonfinite values, invalid IDs and negative allocations get rejected-row dispositions. File-level encoding/header/size/row-limit failures reject the entire input.

Dependencies: `consumer,prerequisite,inseparable`, boolean `true`/`false`. Prerequisite must be in the same or earlier wave than consumer. Inseparable edges and directed cycles form protected groups. Unknown endpoints are retained as unresolved findings; absent or partial maps do not establish completeness. Source file hash and CSV record number (header is record 1) survive normalization.
