class Easytier < Formula
  desc "Decentralized mesh VPN with WireGuard support"
  homepage "https://easytier.cn/"
  arch = on_arch_conditional arm: "aarch64", intel: "x86_64"
  url "https://github.com/EasyTier/EasyTier/releases/download/v2.6.4/easytier-macos-#{arch}-v2.6.4.zip"
  sha256 on_arch_conditional(
    arm:   "4be1882d1aa36d31c1d6ba0596f2cf8a097e371f8da124212324b2e0f8df7e4b",
    intel: "89fc28a6e6995259d76ce3f11775220e8a21c760e94df91a6a9db30a69b6982e",
  )
  license "LGPL-3.0-only"

  livecheck do
    url :url
    strategy :github_latest
  end

  depends_on :macos

  def install
    bin.install "easytier-core", "easytier-cli"
    generate_completions_from_executable(bin/"easytier-core", "--gen-autocomplete")
    generate_completions_from_executable(bin/"easytier-cli", "gen-autocomplete")

    pkgshare.mkpath
    (pkgshare/"config.toml.example").write <<~TOML
      instance_name = "default"
      dhcp = true
      listeners = ["tcp://0.0.0.0:11010", "udp://0.0.0.0:11010"]
      rpc_portal = "127.0.0.1:15888"

      [network_identity]
      network_name = "replace-with-your-network-name"
      network_secret = "replace-with-your-network-secret"

      # [[peer]]
      # uri = "tcp://your-peer-host:11010"
    TOML
  end

  post_install_steps do
    mkdir_p "easytier", base: :etc
  end

  def caveats
    <<~EOS
      Create #{etc}/easytier/config.toml before starting the service. An example is installed at #{opt_pkgshare}/config.toml.example.

      Stop any EasyTier GUI-managed instance before starting this service. Configuration and state in #{etc}/easytier and #{var}/lib/easytier are preserved on uninstall.
    EOS
  end

  service do
    run [opt_bin/"easytier-core", "--config-file", etc/"easytier/config.toml"]
    keep_alive true
    require_root true
    working_dir var/"lib/easytier"
    log_path var/"log/easytier.log"
    error_log_path var/"log/easytier.log"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/easytier-core --version")
    assert_match version.to_s, shell_output("#{bin}/easytier-cli --version")
    system bin/"easytier-core", "--config-file", pkgshare/"config.toml.example", "--check-config"
  end
end
