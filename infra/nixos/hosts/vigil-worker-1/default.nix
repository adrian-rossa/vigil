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

  # k3s/CNI requires iptables to traverse bridged pod traffic so Service
  # ClusterIP -> Pod DNAT forwarding works. Without this pin the live value
  # drifts to 0 and all ClusterIP connections time out on this node.
  boot.kernel.sysctl = {
    "net.bridge.bridge-nf-call-iptables" = 1;
  };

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
