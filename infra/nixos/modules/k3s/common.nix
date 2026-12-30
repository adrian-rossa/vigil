{ ... }:
{
  systemd.services.k3s = {
    wants = [ "network-online.target" ];
    after = [ "network-online.target" ];
  };

  networking.firewall.allowedTCPPorts = [ 9100 ];
}
