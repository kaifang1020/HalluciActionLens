# Anonymization checklist

The public repository must use a fresh Git history. It must not be a fork,
mirror, or filtered copy of the private repository.

- [ ] No author names, emails, usernames, institution names, or personal URLs.
- [ ] No original `.git` directory, commit metadata, remote, branches, or tags.
- [ ] No absolute local paths or institutional filesystem/cluster paths.
- [ ] No `.env`, API keys, tokens, private keys, cloud project IDs, or auth files.
- [ ] No document metadata or generated artifact metadata identifying authors.
- [ ] No internal handoff notes, personal TODOs, or named annotation comments.
- [ ] Free-text trajectories checked for identifiers and sensitive values.
- [ ] Fresh local Git identity set to a neutral review identity.
- [ ] Anonymous hosting account has no public linkage to author accounts.
- [ ] Double-blind venue policy checked before linking external data storage.

An automated string scan is necessary but insufficient: trajectory text and
PDF metadata require manual or format-aware review.
