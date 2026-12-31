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

The update workflow checks the latest stable GitHub release every six hours. It waits for the binary and checksum file, then compares the downloaded binary with both the file and GitHub's SHA-256 digest. It refuses to downgrade or replace a published version. You can also run the workflow manually or run `python3 scripts/update.py` in a checkout.
