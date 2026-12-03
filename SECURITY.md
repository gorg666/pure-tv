# Security

## Reporting

If you find a security issue, please open a private report via your preferred secure channel with the maintainer handle **gorg666** (do not file public issues for undisclosed exploits).

## Scope

- Pure TV engine CLI and recovery tooling
- Profiles and installer scripts in this repository

Out of scope: third-party launcher APKs you build or sideload separately.

## Secrets

Never commit:

- ADB keys, keystores (`*.jks`), or TV backup JSON containing serials
- `.env` files with credentials

CI runs a basic grep for PEM private key headers; this is not a substitute for review.