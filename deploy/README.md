# MovieLand deploy

Run everything from this directory (`deploy/`, next to `compose.yaml`).

## Once

1. Run:

```shell
ansible-galaxy collection install -r requirements.yml
```

2. Put the vault password into `.vault_pass` (gitignored)
3. Set the server IP in `inventory/prod.yml`

## Secrets

1. Registry + DB config (vault vars)

```shell
cp secrets/vault.example.yml group_vars/all/vault.yml   # fill in, then:
ansible-vault encrypt group_vars/all/vault.yml
ansible-vault edit group_vars/all/vault.yml             # later changes
```

2. prod env file (`.env` on the server) -- re-run after every change

```shell
ansible-vault encrypt ../.prod.env --output secrets/prod.env.vault
```

`DB*NAME` / `DB_USER` / `DB_PASSWORD` in `.prod.env` must match `vault_db*\*`.

## Deploy

```shell
ansible-playbook site.yml                                      # without DB restore
ansible-playbook site.yml -e restore_from=~/path/to/dump.dump  # with DB restore
```

Restore runs only if `/var/lib/movieland/.db_restored` does not exist on the server; delete it to restore again.

## Handy

```shell
ansible-playbook site.yml --tags app          # only compose/.env/restore/up
ansible-playbook site.yml --check --diff      # dry run
```
