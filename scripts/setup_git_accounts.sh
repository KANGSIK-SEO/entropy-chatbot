#!/bin/zsh
set -euo pipefail

project_dir="${0:A:h:h}"
ssh_dir="$HOME/.ssh"
config_file="$ssh_dir/config"

typeset -a account_aliases emails
account_aliases=(github-maintainer github-chatbot github-ui)
emails=(kangsikseoul@icloud.com toolofuture@outlook.com kstobit@naver.com)

mkdir -p "$ssh_dir"
chmod 700 "$ssh_dir"
touch "$config_file"
chmod 600 "$config_file"

for index in {1..3}; do
  alias_name="${account_aliases[$index]}"
  email="${emails[$index]}"
  key_file="$ssh_dir/id_ed25519_$alias_name"

  if [[ ! -f "$key_file" ]]; then
    ssh-keygen -t ed25519 -C "$email" -f "$key_file" -N ""
  fi

  if ! grep -q "^Host $alias_name$" "$config_file"; then
    {
      echo ""
      echo "Host $alias_name"
      echo "  HostName github.com"
      echo "  User git"
      echo "  IdentityFile $key_file"
      echo "  IdentitiesOnly yes"
    } >> "$config_file"
  fi
done

git -C "$project_dir" config user.name "kangsikseoul"
git -C "$project_dir" config user.email "kangsikseoul@icloud.com"

echo ""
echo "완료: 아래 공개키를 각 GitHub 계정의 Settings > SSH keys에 등록하세요."
for index in {1..3}; do
  alias_name="${account_aliases[$index]}"
  email="${emails[$index]}"
  echo ""
  echo "[$email]"
  cat "$ssh_dir/id_ed25519_$alias_name.pub"
done
