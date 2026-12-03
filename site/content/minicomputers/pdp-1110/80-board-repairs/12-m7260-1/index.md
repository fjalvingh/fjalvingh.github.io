# M7260 #1 (Rev.E)

This board does execute a BR .-2 at 1000 without issue. But trying to boot from the m9312 stops immediately with a halt at 165146, i.e. immediately after the first instruction (165144). The instructions at the start of that PROM are:

![The first instructions of the boot PROM](prom-1.png)

The logic analyzer trace shows:

![Logic analyzer trace of the failing instruction](la-1.png)

We see the following microsteps:

| MPC | Name | What it does |
| --- | ---- | ------------ |
| 100 | CS-1 | Console start switch |
| 322 | CS-2 | Console start switch, BA, B -< R[17] Load B with the "load address" reg |
| 321 | CS-3 | Console start; PC <- B, BUT Service |
| 062 | F-1  | BA <- PC; DATI Instruction fetch |
| 053 | F-2  | B = PC + 2 |
| 365 | F-3  | PC = B; CKOFF |
| 364 | F-4  | B, IR=Unibus data |
| 061 | F-5  | B = B SEX; BUT IR DECODE |
| 203 | S1-1 | BA=R[s]; DATI; CKOFF; ALLOW BYTE Source operand for source mode 1 (reg deferred) |
| 244 | S1-2 | B=Unibus data; BUT BYTE; GOTO S0-2 |
| 007 | S0-2 | Source operand; Source mode 0 (reg) get source data |
| 010 | ERT  | Error trap |

The code gets into a trap when it runs the 1st instruction.




