# Security Policy

## Data handling

MBP's Media Resizer is a fully local tool. It:

- processes files **only** on your own machine — nothing is uploaded
- stores **no credentials**, API tokens, or account information of any kind
- writes output **only** to the folder you choose in the app (or an optional `Resized` subfolder)
- sends **no** network requests; Video Mode invokes `ffmpeg` locally on `PATH`

There is no configuration file, no cloud backend, and no telemetry. Your media never leaves your computer.

## Reporting a vulnerability

This is a personal project. To report a security issue, open a private discussion or contact the maintainer directly. Do **not** open a public issue that includes personal data or file paths.

## Supported versions

Only the latest release is supported.
