# How to run
```
uv run --env-file .env local-eye
<!-- uv run local-eye -->
```


1. generate new key by write :
python -c "import secrets; print(secrets.token_hex(32))"   in terminal


2.  Create a `.env` file in the project root (next to `pyproject.toml`) and add:

   ```
   JWT_SECRET_KEY=your_secret_key
   ```
Replace `your_secret_key` with a generated key (without brackets or quotations ).



3. run using :  uv run --env-file .env local-eye
