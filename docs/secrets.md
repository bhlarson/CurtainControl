# Credentials and secrets

The [initial system definition](curtain-control-requirements.md#initial-system-definition), [deployment requirements](curtain-control-requirements.md#program-environment), and [FR-011](curtain-control-requirements.md#functional-requirements) define the credentials contract. This guide does not add providers or credential fields.

- Keep ordinary settings in `config.yaml` and provider secrets in private YAML selected by `--credentials PATH`. Start from [the placeholder example](../creds.example.yaml); never commit or expose the populated file. Use the deployment requirements for Raspberry Pi ownership and permissions.
- Only enabled providers require credentials. The [initial implementation](initial-system.md) starts no providers and does not read the credential file. The specified [NWS integration](curtain-control-requirements.md#weather-service) does not require a key. There are no browser-authentication, Alexa, or database credentials in the active scope.
- Validate required credentials before serving. Report missing or invalid required credentials without exposing their values or raw parser inputs. Keep secrets out of browser assets, responses, logs, recordings, and reports.
- Use restricted temporary files and sentinel values for credential tests. Check rejection, redaction, and inactive-provider behavior without reading real developer credentials or calling a live service.
