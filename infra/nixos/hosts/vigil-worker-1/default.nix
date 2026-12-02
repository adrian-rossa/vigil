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

  # Explicit, valid k3s unit replacing the generated unit that reported
  # "Unit k3s.service has a bad unit file setting." during activation.
  systemd.services.k3s = {
    description = "Lightweight Kubernetes (k3s)";
    documentation = [ "https://rancher.com/docs/k3s/latest/en/" ];
    after = [ "network-online.target" "firewall.service" ];
    wants = [ "network-online.target" ];
    wantedBy = [ "multi-user.target" ];
    serviceConfig = {
      Type = "notify";
      KillMode = "process";
      Delegate = "yes";
      LimitNOFILE = 1048576;
      LimitNPROC = "infinity";
      LimitCORE = "infinity";
      TasksMax = "infinity";
      Restart = "always";
      RestartSec = 5;
      ExecStartPre = "-/bin/sh -c 'rm -rf /run/flannel/flannel_docker_opts.env'";
      ExecStart = "${pkgs.k3s}/bin/k3s server --node-ip=${meta.hostIp}";
      ExecStop = "${pkgs.k3s}/bin/k3s-killall.sh";
      ExecStopPost = "-/bin/sh -c 'rm -rf /var/lib/kubelet/plugins/*/csi.sock'";
    };
  };

  services.vigilAutoReconciler.enable = true;
}