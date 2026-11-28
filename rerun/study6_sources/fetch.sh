#!/bin/sh
# Fetch the third-party survey PDFs used in study 6. They are not redistributed
# in this repository. Run from this directory. Publishers own the files.
set -e
cd "$(dirname "$0")"
fetch() {
  dest="$1"
  url="$2"
  if [ -f "$dest" ]; then
    echo "already present: $dest"
    return
  fi
  echo "fetching $dest"
  curl -fsSL -o "$dest" "$url"
}
fetch crosstabs_Mandela_Effect.pdf \
  "https://d3nkl3psvxxpe9.cloudfront.net/documents/toplines_Mandela_Effect.pdf"
fetch crosstabs_Civics_Test.pdf \
  "https://d3nkl3psvxxpe9.cloudfront.net/documents/toplines_Civics_Test.pdf"
fetch Columbus_Day__Indigenous_Peoples__Day__and_Leif_Erikson_Day_poll_results.pdf \
  "https://d3nkl3psvxxpe9.cloudfront.net/documents/Columbus_Day__Indigenous_Peoples__Day__and_Leif_Erikson_Day_poll_results.pdf"
fetch Common_Health_Beliefs_poll_results.pdf \
  "https://ygo-assets-websites-editorial-emea.yougov.net/documents/Common_Health_Beliefs_poll_results.pdf"
fetch tabs_OPI_jurassic_world_20150617.pdf \
  "https://ygo-assets-websites-editorial-emea.yougov.net/documents/toplines_OPI_jurassic_world_20150617.pdf"
echo "done"
