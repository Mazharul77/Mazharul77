"""Build the GitHub stat cards shown in the README (assets/stats/*.svg).

Reads the numbers from the GitHub GraphQL API with the token in GH_TOKEN and
writes four images: overview, languages, streak and calendar. Private work is
counted when "Private contributions" is switched on in the profile's
contribution settings.

Run from the repository root:  GH_TOKEN=... python3 scripts/build_stats.py
"""
import datetime as dt
import json
import os
import urllib.request

LOGIN = os.environ.get('GH_LOGIN', 'Mazharul77')
OUT = os.path.join(os.path.dirname(__file__), '..', 'assets', 'stats')

BG, BORDER, TITLE, TEXT, MUTED = '#0d1117', '#30363d', '#2dd4bf', '#c9d1d9', '#8b949e'
LEVELS = ['#161b22', '#0e4429', '#006d32', '#26a641', '#39d353']
FONT = "font-family=\"-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif\""
MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def gql(query, variables=None):
    body = json.dumps({'query': query, 'variables': variables or {}}).encode()
    request = urllib.request.Request(
        'https://api.github.com/graphql', data=body,
        headers={'Authorization': 'bearer ' + os.environ['GH_TOKEN'], 'User-Agent': 'profile-stats'})
    with urllib.request.urlopen(request, timeout=60) as response:
        payload = json.loads(response.read().decode())
    if payload.get('errors'):
        raise SystemExit('GitHub API error: %s' % payload['errors'][0].get('message'))
    return payload['data']


def fetch():
    head = gql('''query($login:String!){ user(login:$login){
      name createdAt
      contributionsCollection{
        contributionYears totalCommitContributions totalPullRequestContributions
        totalIssueContributions totalPullRequestReviewContributions restrictedContributionsCount
        contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } } }
      repositories(first:100, ownerAffiliations:OWNER, isFork:false, privacy:PUBLIC){
        totalCount nodes{ stargazerCount
          languages(first:10, orderBy:{field:SIZE,direction:DESC}){ edges{ size node{ name color } } } } } } }''',
               {'login': LOGIN})['user']
    years = head['contributionsCollection']['contributionYears']
    parts = ' '.join(
        'y%d: contributionsCollection(from:"%d-01-01T00:00:00Z", to:"%d-12-31T23:59:59Z"){ '
        'contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } } }'
        % (year, year, year) for year in years)
    per_year = gql('query($login:String!){ user(login:$login){ %s } }' % parts, {'login': LOGIN})['user']
    days = {}
    for block in per_year.values():
        for week in block['contributionCalendar']['weeks']:
            for day in week['contributionDays']:
                days[day['date']] = day['contributionCount']
    return head, days


def streaks(days):
    today = dt.datetime.now(dt.timezone.utc).date()
    ordered = sorted(d for d in days if dt.date.fromisoformat(d) <= today)
    longest = (0, None, None)
    run, start = 0, None
    for key in ordered:
        if days[key] > 0:
            if run == 0:
                start = key
            run += 1
            if run > longest[0]:
                longest = (run, start, key)
        else:
            run = 0
    # current streak: back from today (a day without work today does not break it yet)
    cursor = today
    if days.get(cursor.isoformat(), 0) == 0:
        cursor -= dt.timedelta(days=1)
    current, end = 0, cursor
    while days.get(cursor.isoformat(), 0) > 0:
        current += 1
        cursor -= dt.timedelta(days=1)
    current_range = (cursor + dt.timedelta(days=1), end) if current else (None, None)
    first = next((d for d in ordered if days[d] > 0), None)
    total = sum(days[d] for d in ordered)
    return total, first, current, current_range, longest


def nice(day):
    if not day:
        return ''
    if isinstance(day, str):
        day = dt.date.fromisoformat(day)
    return '%s %d' % (MONTHS[day.month - 1], day.day)


def frame(width, height, inner, label):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" '
            'aria-label="%s"><rect x="0.5" y="0.5" width="%d" height="%d" rx="10" fill="%s" stroke="%s"/>%s</svg>\n'
            % (width, height, width, height, label, width - 1, height - 1, BG, BORDER, inner))


def text(x, y, value, size=14, fill=TEXT, weight='400', anchor='start'):
    return ('<text x="%s" y="%s" %s font-size="%d" font-weight="%s" fill="%s" text-anchor="%s">%s</text>'
            % (x, y, FONT, size, weight, fill, anchor, value))


def overview(head):
    cc = head['contributionsCollection']
    repos = head['repositories']
    stars = sum(node['stargazerCount'] for node in repos['nodes'])
    rows = [
        ('Commits (last year)', cc['totalCommitContributions']),
        ('Pull requests', cc['totalPullRequestContributions']),
        ('Issues', cc['totalIssueContributions']),
        ('Reviews', cc['totalPullRequestReviewContributions']),
        ('Private contributions', cc['restrictedContributionsCount']),
        ('Public repositories', repos['totalCount']),
        ('Stars earned', stars),
    ]
    first_name = (head.get('name') or LOGIN).split()[0]
    inner = [text(24, 36, "%s's GitHub Stats" % first_name, 17, TITLE, '700')]
    rows = [row for row in rows if row[1]]
    y = 64 + (7 - len(rows)) * 10
    for label, value in rows:
        inner.append('<circle cx="30" cy="%d" r="3.5" fill="%s"/>' % (y - 5, TITLE))
        inner.append(text(44, y, label, 13.5))
        inner.append(text(292, y, '{:,}'.format(value), 13.5, '#f0f6fc', '700', 'end'))
        y += 21
    total = cc['contributionCalendar']['totalContributions']
    inner.append('<circle cx="392" cy="112" r="52" fill="none" stroke="%s" stroke-width="7"/>' % BORDER)
    inner.append('<circle cx="392" cy="112" r="52" fill="none" stroke="%s" stroke-width="7" '
                 'stroke-dasharray="270 327" stroke-linecap="round" transform="rotate(-90 392 112)"/>' % TITLE)
    inner.append(text(392, 119, '{:,}'.format(total), 26, '#f0f6fc', '700', 'middle'))
    inner.append(text(392, 186, 'contributions, last year', 11.5, MUTED, '400', 'middle'))
    return frame(480, 215, ''.join(inner), 'GitHub stats')


def languages(head):
    sizes, colors = {}, {}
    for node in head['repositories']['nodes']:
        for edge in node['languages']['edges']:
            name = edge['node']['name']
            sizes[name] = sizes.get(name, 0) + edge['size']
            colors[name] = edge['node']['color'] or '#8b949e'
    grand = sum(sizes.values()) or 1
    top = [item for item in sorted(sizes.items(), key=lambda item: -item[1]) if item[1] / grand >= 0.005][:6]
    total = sum(size for _, size in top) or 1
    inner = [text(24, 36, 'Most Used Languages', 17, TITLE, '700')]
    x, bar_w = 24.0, 352.0
    inner.append('<clipPath id="bar"><rect x="24" y="52" width="352" height="10" rx="5"/></clipPath><g clip-path="url(#bar)">')
    for name, size in top:
        width = bar_w * size / total
        inner.append('<rect x="%.2f" y="52" width="%.2f" height="10" fill="%s"/>' % (x, width, colors[name]))
        x += width
    inner.append('</g>')
    for index, (name, size) in enumerate(top):
        col, row = index % 2, index // 2
        cx, cy = 30 + col * 180, 92 + row * 27
        inner.append('<circle cx="%d" cy="%d" r="5" fill="%s"/>' % (cx, cy - 5, colors[name]))
        inner.append(text(cx + 14, cy, name, 13.5, TEXT, '600'))
        inner.append(text(cx + 150, cy, '%.1f%%' % (100.0 * size / total), 12.5, MUTED, '400', 'end'))
    return frame(400, 215, ''.join(inner), 'Most used languages')


def streak_card(days):
    total, first, current, current_range, longest = streaks(days)
    inner = []
    for x in (300, 600):
        inner.append('<line x1="%d" y1="28" x2="%d" y2="152" stroke="%s"/>' % (x, x, BORDER))
    inner.append(text(150, 82, '{:,}'.format(total), 34, '#f0f6fc', '700', 'middle'))
    inner.append(text(150, 112, 'Total Contributions', 15, TEXT, '400', 'middle'))
    inner.append(text(150, 136, '%s, %s - Present' % (nice(first), first[:4]) if first else '', 12, MUTED, '400', 'middle'))
    inner.append('<circle cx="450" cy="70" r="40" fill="none" stroke="%s" stroke-width="5"/>' % TITLE)
    inner.append(text(450, 81, str(current), 30, '#f0f6fc', '700', 'middle'))
    inner.append(text(450, 136, 'Current Streak', 15, TITLE, '700', 'middle'))
    if current:
        inner.append(text(450, 156, '%s - %s' % (nice(current_range[0]), nice(current_range[1])), 12, MUTED, '400', 'middle'))
    inner.append(text(750, 82, str(longest[0]), 34, '#f0f6fc', '700', 'middle'))
    inner.append(text(750, 112, 'Longest Streak', 15, TEXT, '400', 'middle'))
    if longest[0]:
        inner.append(text(750, 136, '%s - %s' % (nice(longest[1]), nice(longest[2])), 12, MUTED, '400', 'middle'))
    return frame(900, 175, ''.join(inner), 'Contribution streak')


def level(count, peak):
    if count <= 0:
        return 0
    step = max(peak / 4.0, 1.0)
    return min(4, int((count - 1) // step) + 1)


def calendar_card(head):
    calendar = head['contributionsCollection']['contributionCalendar']
    weeks = calendar['weeks']
    peak = max([day['contributionCount'] for week in weeks for day in week['contributionDays']] or [1])
    cell, gap, left, top = 13, 3, 46, 62
    inner = [text(24, 34, 'Contribution Calendar', 17, TITLE, '700')]
    starts = []          # (week index, month) where a new month begins
    last_month = None
    for index, week in enumerate(weeks):
        month = dt.date.fromisoformat(week['contributionDays'][0]['date']).month
        if month != last_month:
            starts.append((index, month))
        last_month = month
    for position, (index, month) in enumerate(starts):
        following = starts[position + 1][0] if position + 1 < len(starts) else len(weeks) + 3
        if following - index >= 3:
            inner.append(text(left + index * (cell + gap), top - 8, MONTHS[month - 1], 11, MUTED))
    for index, week in enumerate(weeks):
        x = left + index * (cell + gap)
        for day in week['contributionDays']:
            weekday = (dt.date.fromisoformat(day['date']).weekday() + 1) % 7   # Sunday on top
            y = top + weekday * (cell + gap)
            inner.append('<rect x="%d" y="%d" width="%d" height="%d" rx="2.5" fill="%s"><title>%s: %d</title></rect>'
                         % (x, y, cell, cell, LEVELS[level(day['contributionCount'], peak)], day['date'],
                            day['contributionCount']))
    for label, weekday in (('Mon', 1), ('Wed', 3), ('Fri', 5)):
        inner.append(text(18, top + weekday * (cell + gap) + 11, label, 11, MUTED))
    bottom = top + 7 * (cell + gap) + 18
    inner.append(text(24, bottom, '{:,} contributions in the last year'.format(calendar['totalContributions']), 12.5, TEXT))
    lx = 900 - 24 - 5 * (cell + gap) - 40
    inner.append(text(lx - 8, bottom, 'Less', 11, MUTED, '400', 'end'))
    for index, color in enumerate(LEVELS):
        inner.append('<rect x="%d" y="%d" width="%d" height="%d" rx="2.5" fill="%s"/>'
                     % (lx + index * (cell + gap), bottom - 11, cell, cell, color))
    inner.append(text(lx + 5 * (cell + gap) + 4, bottom, 'More', 11, MUTED))
    return frame(900, bottom + 18, ''.join(inner), 'Contribution calendar')


def main():
    head, days = fetch()
    os.makedirs(OUT, exist_ok=True)
    cards = {
        'overview.svg': overview(head),
        'languages.svg': languages(head),
        'streak.svg': streak_card(days),
        'calendar.svg': calendar_card(head),
    }
    for name, content in cards.items():
        with open(os.path.join(OUT, name), 'w', encoding='utf-8') as handle:
            handle.write(content)
    cc = head['contributionsCollection']
    print('cards written; last year total %d, private %d' % (
        cc['contributionCalendar']['totalContributions'], cc['restrictedContributionsCount']))


if __name__ == '__main__':
    main()
