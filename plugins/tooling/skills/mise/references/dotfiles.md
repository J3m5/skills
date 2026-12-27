# Edit an existing file

Use [managed files](https://mise.jdx.dev/dotfiles/managed.html) for
links, copies or Tera-rendered targets. For a region of a file see
[edits and blocks](https://mise.jdx.dev/dotfiles/edits.html). Use a block
only with agreement on ownership. For owner, group or mode requirements
check [bootstrap files](../../mise-bootstrap/SKILL.md).

Inspect `mise dot diff` after reviewing the template and its inputs.
In a disposable copy change text inside and outside the block. Check
which edits survive, repeat the operation and test recovery. A full
render can replace local work, and a block can replace edits inside it.
Keep conflicts manual. Avoid blanket confirmation. For local history
of a live file inspect `mise dot track` separately.
