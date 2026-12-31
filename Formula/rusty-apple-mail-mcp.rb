class RustyAppleMailMcp < Formula
  desc "Read and search local Apple Mail messages from the CLI or an MCP client"
  homepage "https://github.com/like-a-freedom/rusty_apple_mail_mcp"
  url "https://github.com/like-a-freedom/rusty_apple_mail_mcp/releases/download/v1.17.0/rusty_apple_mail_mcp_macos_aarch64", using: :nounzip
  version "1.17.0"
  sha256 "d454241bb5b9c408574fb91a0777961c1749c5a4974258eb4f1d547d9f6f42a3"

  livecheck do
    url :homepage
    strategy :github_latest
  end

  depends_on arch: :arm64
  depends_on :macos

  def install
    bin.install "rusty_apple_mail_mcp_macos_aarch64" => "rusty_apple_mail_mcp"
  end

  def caveats
    <<~EOS
      To read Apple Mail, give the terminal or MCP client that starts the server
      Full Disk Access in System Settings > Privacy & Security.
      For MCP clients, set the command to #{opt_bin}/rusty_apple_mail_mcp.
    EOS
  end

  test do
    assert_equal "rusty_apple_mail_mcp #{version}", shell_output("#{bin}/rusty_apple_mail_mcp --version").strip
    assert_match "apple-mail-cli", shell_output("#{bin}/rusty_apple_mail_mcp skills list")
  end
end
