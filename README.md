# Homebrew tap

Install [Rusty Apple Mail MCP](https://github.com/like-a-freedom/rusty_apple_mail_mcp) on an Apple Silicon Mac with Homebrew.

```sh
brew install like-a-freedom/tap/rusty-apple-mail-mcp
rusty_apple_mail_mcp --version
```

The formula installs the prebuilt release. You do not need Rust. To read mail, first sync Apple Mail and give the terminal or MCP client that starts the server Full Disk Access in System Settings → Privacy & Security.

If you also installed the app with Cargo, use this command to get the stable Homebrew path for your MCP client.

```sh
echo "$(brew --prefix rusty-apple-mail-mcp)/bin/rusty_apple_mail_mcp"
```

## Upgrade

```sh
brew update
brew upgrade rusty-apple-mail-mcp
```

## Remove

```sh
brew uninstall rusty-apple-mail-mcp
brew untap like-a-freedom/tap
```

## Maintenance

After a stable release uploads its macOS binary and SHA-256 file, the [release workflow](https://github.com/like-a-freedom/rusty_apple_mail_mcp/actions/workflows/ci.yml) updates this tap. The updater checks the release tag and verifies the download against the checksum file and GitHub’s digest. It refuses to downgrade or replace a published version.

To retry, run [Update Homebrew](https://github.com/like-a-freedom/rusty_apple_mail_mcp/actions/workflows/homebrew.yml) on `main`. Leave the tag empty to use the latest stable release. To check changes locally, run `python3 scripts/update.py` and inspect `git diff`.
