## Opțiunea 5: verifică dacă secvența este acceptată

| Secvența | Rezultat | De ce |
| --- | --- | --- |
| `0x1F` | acceptată | constantă hexazecimală: `start -0→ zero -x→ prefix_hexa -1→ hexa -F→ hexa`; se termină în `hexa`, care e stare finală |
| `1'000u` | acceptată | zecimal cu separator de cifre și sufix unsigned: `start -1→ zecimal -'→ zecimal_sep -0→ zecimal -0→ zecimal -0→ zecimal -u→ suf_u`; `suf_u` e stare finală |
| `08` | NU | `start -0→ zero`, iar din `zero` nu există tranziție cu `8`: un 0 la început înseamnă octal, iar 8 nu e cifră octală; automatul se blochează |
| `0x` | NU | `start -0→ zero -x→ prefix_hexa`; secvența se termină, dar `prefix_hexa` nu e stare finală: după `0x` trebuie cel puțin o cifră hexa |

## Opțiunea 6: cel mai lung prefix acceptat

| Secvența | Rezultat | De ce |
| --- | --- | --- |
| `0x1Fzq` | `0x1Fz` | automatul trece prin `hexa` și ajunge în `suf_z` (finală) după `z`; la `q` nu mai are tranziție și se oprește; ultima stare finală a fost după `0x1Fz` |
| `123uLL;` | `123uLL` | `123` → `zecimal`, `u` → `suf_u`, `L` → `suf_uL`, `L` → `suf_gata` (finală); la `;` se oprește |
| `abc` | niciun prefix | din `start` nu există tranziție cu `a` (o constantă începe cu o cifră), deci automatul se oprește imediat fără să fi trecut printr-o stare finală |
| `'12` | niciun prefix | din `start` nu există tranziție cu `'`: separatorul poate sta doar între cifre, nu la început |

Cel mai lung prefix se găsește parcurgând secvența prin automat și reținând ultima poziție în care automatul a fost într-o stare finală. Parcurgerea se oprește când nu mai există tranziție.
