#!/bin/sh
# The user documentation is the same in both languages, shows only
# pictures that exist or that the release writes, and says on the modules'
# pages what their descriptions in the panel leave out.
#
#   tests/project/docs.sh
#
# Every docs/<lang>/ holds the same files as docs/en/, by name (CLAUDE.md:
# the same file names, always in sync); a language is a folder of docs/
# other than dev/ and images/. A picture a document shows is in
# docs/images/<lang>/, or is one the release run writes there
# (tests/lib/doc-screenshots.txt), so that a document never shows a
# picture nothing makes. A document shows its own language's pictures,
# with one exception: the Debian installer's, taken by hand, which the
# French guide borrows from the English one (D132).

set -u

REPO_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$REPO_ROOT"
failed=0

languages="$(for dir in docs/*/; do basename "$dir"; done | grep -vx 'dev\|images')"

en="$(cd docs/en && find . -name '*.md' | sort)"
for lang in $languages; do
    [ "$lang" = en ] && continue
    other="$(cd "docs/$lang" && find . -name '*.md' | sort)"
    if [ "$en" != "$other" ]; then
        echo "FAIL  docs/en and docs/$lang hold different files:" >&2
        printf '%s\n' "$en" | sed 's/^/  en: /' >&2
        printf '%s\n' "$other" | sed "s/^/  $lang: /" >&2
        failed=$((failed + 1))
    else
        echo "PASS  docs/en and docs/$lang hold the same files"
    fi
done

written="$(grep -v '^#' tests/lib/doc-screenshots.txt | awk 'NF == 2 { print $2 }')"
for lang in $languages; do
    missing=""
    foreign=""
    readme=README.md
    [ "$lang" = en ] || readme="README.$lang.md"
    for doc in $readme $(find docs/$lang -name '*.md'); do
        for picture in $(grep -o "images/$lang/[a-z0-9-]*\.png" "$doc" | sed "s|.*/||" | sort -u); do
            [ -f "docs/images/$lang/$picture" ] && continue
            echo "$written" | grep -qx "$picture" && continue
            missing="$missing $doc:$picture"
        done
        for picture in $(grep -o "images/[a-z]*/[a-z0-9-]*\.png" "$doc" | grep -v "^images/$lang/" | sort -u); do
            case "$lang:$picture" in
                fr:images/en/install-debian-*.png) [ -f "docs/$picture" ] && continue ;;
            esac
            foreign="$foreign $doc:$picture"
        done
    done
    if [ -n "$missing" ]; then
        echo "FAIL  pictures shown in $lang that nothing makes:$missing" >&2
        failed=$((failed + 1))
    else
        echo "PASS  every picture the $lang documents show exists or is written by the release"
    fi
    if [ -n "$foreign" ]; then
        echo "FAIL  pictures of another language shown in $lang:$foreign" >&2
        failed=$((failed + 1))
    else
        echo "PASS  the $lang documents show their own language's pictures"
    fi
done

# A door to someone else's site says on its page in the guide that Kidux is
# not affiliated with the site's owner, which its description in the panel
# leaves out (D125). Each page says it in its own words; they share the
# negation and the word for affiliation, or for a tie, in one sentence with
# the owner's name.
for door in codecombat:CodeCombat "expedition-code:Expedition Code" gmail:Google simulations:PhET; do
    module="${door%%:*}"
    owner="${door#*:}"
    for lang in $languages; do
        page="docs/$lang/modules/$module.md"
        case "$lang" in
            en) said="Kidux (is not|has no) [^.|]*affiliat[^.|]*$owner" ;;
            es) said="Kidux no [^.|]*afilia[^.|]*$owner" ;;
            fr) said="Kidux n'[^.|]*(affili|lien)[^.|]*$owner" ;;
            *) said="no sentence known for $lang" ;;
        esac
        if grep -Eq "$said" "$page"; then
            echo "PASS  $page says Kidux is not affiliated with $owner"
        else
            echo "FAIL  $page does not say Kidux is not affiliated with $owner" >&2
            failed=$((failed + 1))
        fi
    done
done

# Kydux's page says the game is played without Kidux too, at its own address
# (D120), which its description in the panel leaves out.
for page in "docs/en/modules/kydux.md:Without Kidux" "docs/es/modules/kydux.md:Sin Kidux" \
        "docs/fr/modules/kydux.md:Sans Kidux"; do
    file="${page%%:*}"
    row="${page#*:}"
    if grep -Eq "^\| \*\*$row\*\* \|.*kydux\.kidux\.org" "$file"; then
        echo "PASS  $file says the game is played without Kidux, at kydux.kidux.org"
    else
        echo "FAIL  $file does not say the game is played without Kidux, at kydux.kidux.org" >&2
        failed=$((failed + 1))
    fi
done

exit $failed
