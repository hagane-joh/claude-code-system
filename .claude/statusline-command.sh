#!/bin/sh
input=$(cat)

# Current working directory (basename only)
cwd=$(echo "$input" | jq -r '.workspace.current_dir // .cwd // empty')
dir=$(basename "$cwd")

# Model display name
model=$(echo "$input" | jq -r '.model.display_name // empty')

# Context usage
used=$(echo "$input" | jq -r '.context_window.used_percentage // empty')
remaining=$(echo "$input" | jq -r '.context_window.remaining_percentage // empty')

# Rate limits
five_pct=$(echo "$input" | jq -r '.rate_limits.five_hour.used_percentage // empty')
week_pct=$(echo "$input" | jq -r '.rate_limits.seven_day.used_percentage // empty')

# Build status parts
parts=""

# Directory
[ -n "$dir" ] && parts="$dir"

# Model
[ -n "$model" ] && parts="$parts | $model"

# Context remaining
if [ -n "$remaining" ]; then
  parts="$parts | ctx:$(printf '%.0f' "$remaining")%"
fi

# Rate limits
if [ -n "$five_pct" ] || [ -n "$week_pct" ]; then
  rate=""
  [ -n "$five_pct" ] && rate="5h:$(printf '%.0f' "$five_pct")%"
  [ -n "$week_pct" ] && rate="$rate 7d:$(printf '%.0f' "$week_pct")%"
  parts="$parts | $rate"
fi

printf "%s" "$parts"
