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

  # Bound the Nix store so generations and build artefacts cannot fill the
  # single ext4 root filesystem; unbounded growth here caused the kubelet to
  # enter ephemeral-storage eviction and mark the node DiskPressure.
  nix.gc = {
    automatic = true;
    dates = "daily";
    options = "--delete-older-than 7d";
  };
  nix.settings.auto-optimise-store = true;
  nix.optimise = {
    automatic = true;
    dates = [ "daily" ];
  };

  # Reclaim container images and journals on a schedule. The kubelet's
  # imagefs threshold trips long before this on a node with no GC policy.
  systemd.tmpfiles.rules = [
    "d /var/lib/rancher/k3s/agent/containerd 0755 root root -"
  ];

  services.journald.extraConfig = ''
    SystemMaxUse=1G
    MaxRetentionSec=1week
  '';

  # Raise the container-log ceiling so kubelet-managed log rotation reclaims
  # space proactively instead of letting a single chatty container grow.
  environment.etc."rancher/k3s/config.yaml.d/99-kubelet-gc.yaml".text = ''
    kubelet-arg:
      - "container-log-max-files=3"
      - "container-log-max-size=50Mi"
      - "image-gc-high-threshold=70"
      - "image-gc-low-threshold=50"
  '';

  services.vigilAutoReconciler.enable = true;
}
