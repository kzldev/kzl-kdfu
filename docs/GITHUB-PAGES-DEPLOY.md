# GitHub Pages deployment

Custom domain: dfu.kz.ci
DNS CNAME: dfu.kz.ci -> kzldev.github.io
Publish main at /. Keep Enforce HTTPS disabled to allow legacy runtime HTTP downloads.
KDFU/ and kdfu/ must remain separate paths.
Runtime HTTP and HTTPS responses must match docs/MANIFEST.sha256 before physical device testing.
