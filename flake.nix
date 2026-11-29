{
  description = "Development shell flake";

  inputs = {
    nixpkgs.url = "github:nixos/nixpkgs/nixos-unstable";
    flake-utils.url = "github:numtide/flake-utils";
  };
  outputs =
    {
      nixpkgs,
      flake-utils,
      ...
    }:
    flake-utils.lib.eachDefaultSystem (
      system:
      let
        pkgs = nixpkgs.legacyPackages.${system};
      in
      {
        devShells.default = pkgs.mkShell {
          packages = with pkgs; [
            gnumake
            poetry
            python315
            zizmor
            hadolint
          ];
          shellHook = ''
            export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:${
              with pkgs;
              lib.makeLibraryPath [
                zlib
                stdenv.cc.cc.lib
              ]
            };

            poetry install

            PYTHONPATH=src/
            eval $(poetry env activate)
          '';
        };
      }
    );
}
