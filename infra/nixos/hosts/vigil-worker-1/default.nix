{ config, lib, pkgs, meta, ... }:
{
  imports = [
    ../common
  ];

  boot.initrd.availableKernelModules = [
    "ahci"
    "sd_mod"
    "sr_mod"
    "virtio_pci"
    "virtio_scsi"
    "virtio_blk"
  ];

  # Widen the ephemeral port range. The previous value (32000-32003) provided
  # only 4 outbound ports per connection tuple, exhausting sockets so kubelet
  # readiness probes and nginx proxy_pass connections failed with
  # "cannot assign requested address".
  boot.kernel.sysctl."net.ipv4.ip_local_port_range" = "1024 65535";

  system.stateVersion = "25.05";

  networking.firewall.allowedTCPPorts = [ 22 10250 ];
  networking.firewall.allowedUDPPorts = [ 8472 ];

  services.openssh = {
    enable = true;
    settings = {
      PermitRootLogin = "prohibit-password";
      PasswordAuthentication = false;
    };
  };

  services.vigilAutoReconciler.enable = true;
}