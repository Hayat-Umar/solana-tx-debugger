# /explain-logs

Explain pasted Solana logs and produce a concise failure diagnosis.

## Procedure

1. Run the classifier if the logs are long or noisy:

   ```bash
   python skill/scripts/classify_solana_error.py path/to/log.txt
   ```

2. Read the logs yourself after the classifier.
3. Identify the failing instruction and inner CPI if present.
4. Map custom errors only through source, IDL, or official docs.
5. Return the output contract from `skill/references/output-format.md`.

