[[ -r ~/.bashrc ]] && source ~/.bashrc
alias ff='fastfetch' bt='btop' lg='git log --oneline --graph --decorate -20' ..='cd ..' la='ls -lah --color=auto' gs='git status -sb' dfh='df -h /' ports='ss -lnt'
_friday_branch() {
    local branch
    branch=$(git symbolic-ref --quiet --short HEAD 2>/dev/null || git rev-parse --short HEAD 2>/dev/null) || return
    printf '  ❯  ⎇ %s ' "${branch:0:30}"
}
PROMPT_DIRTRIM=3
LS_COLORS="${LS_COLORS}:di=01;38;2;90;210;255"
export LS_COLORS
_friday_name() {
    local name
    if [[ -r ~/.config/friday/settings ]]; then
        IFS= read -r name < ~/.config/friday/settings
    fi
    printf "%s" "${name:-FRIDAY}"
}
PS1='\[\e]0;\w\a\]\[\e[1;97m\]\u@\[\e[38;2;255;99;110m\]$(_friday_name)\[\e[38;2;184;137;211m\]  ❯  \[\e[38;2;89;225;255m\]📁 \w\[\e[38;2;208;129;255m\]$(_friday_branch)\n\[\e[1;38;2;208;129;255m\]❯ \[\e[0m\]'
