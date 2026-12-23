# Fact sheet (excluded from DataHub sync)
Use in the last three months, % of everyone aged 16 to 74. EU 32.66 (2025), 47.85 (2026). 2026: Norway 71.03, Denmark 67.67, Czechia 62.72 (35.35 in 2025), France 54.58, Bulgaria 45.34 (22.50, x2.02), Germany 41.87 (32.25), Romania 40.08 (17.76, x2.26), Italy 31.19, Serbia 29.16 (lowest of all with 2026). Rose in all 30 countries with both years. EU members at 50% or more: none in 2025 (highest Denmark 48.44; Norway, outside the EU, had 56.32), 22 of 27 in 2026.
EU by age, 2025 to 2026: 16 to 24 63.81 to 75.25 (+11.44); 25 to 34 +17.56; 35 to 44 +19.14; 45 to 54 +18.87; 55 to 64 +14.27; 65 to 74 6.50 to 14.86 (+8.36, one in 6.7). Use did not rise for every age in every country: Greece 65 to 74 went from 10.59 to 10.00.
Aged 16 to 24, 2026: Germany 59.88 and Italy 60.18 (lowest in the EU), Slovakia 92.69, Latvia 91.90, Czechia 91.15, Greece 91.00. EU purposes 2026: private 40.97, work 22.63, study 11.60.
Checked by hand on 2026-12-23: Eurostat's Statistics Explained article "Use of artificial intelligence by individuals" gives the same 48%, 33%, 75%, Denmark 68%, Italy 31%, Norway 71% and 60% "no need". https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Use_of_artificial_intelligence_by_individuals
Denominator: question E1 goes only to people who used the internet in the last three months; unit PC_IND divides by everyone. The reasons use PC_IND_IUAIX, whose label says "individuals who have not used", but the figures imply internet users who had not: in 2026, 28.15 (% of everyone) / 59.86 = 47.0% of people, which is 95.0% online minus 47.85% users.
Doubtful values. Finland 2026, retired or not working: private 6.75, work 34.72 (2025: 14.28 and 2.15); no other country and year has work above private in that group. Finland and Spain 2026 reasons: Finland "did not know how" 83.72 and "no need" 9.88 (2025: 10.27 and 72.27); Spain "did not know they existed" 56.92 and "no need" 5.69 (2025: 24.69 and 35.15), Spanish students 65.72 and 1.29. Bosnia and Herzegovina 2025: 59.79 and 11.59, which could be real. The rules are in scripts/build.py. If Spain and Finland are swapped, the EU's "no need" is too low and "did not know they existed" too high.
Reasons, sum over answers by country: 2025 92 to 100, 2026 93 to 223. All 2026 reasons except ethics carry Eurostat's break flag "b". The main use table has no break flags.
Eurostat flags "u" where 20 to 49 people are behind a figure and withholds it below 20. In 2026 latest.csv this affects Montenegro and Serbia at ages 16 to 24, 55 to 64 and 65 to 74.
Survey size, about 171,000 people aged 16 to 74 in the EU in 2026: section 16 of https://ec.europa.eu/eurostat/cache/metadata/en/isoc_i_esms.htm. Kosovo (57.08 in 2026) is left out: Eurostat's notice excludes commercial reuse of data for countries other than EU, EFTA and official acceding and candidate countries.

```
python3 - <<'E'
import csv
U=list(csv.DictReader(open('data/use.csv')));W=list(csv.DictReader(open('data/reasons.csv')));L=list(csv.DictReader(open('data/latest.csv')))
u={(r['year'],r['country_code'],r['group']):r for r in U};w={(r['year'],r['country_code'],r['group']):r for r in W};T='Aged 16 to 74'
v=lambda y,c,g=T,k='any_use':float(u[y,c,g][k])
both=[r for r in L if r['change_points'] and r['country_code']!='EU'];eu=[r for r in L if r['membership']=='EU member']
print('countries',len(L)-1,'both years',len(both),'rose',sum(float(r['change_points'])>0 for r in both))
print('EU members at 50%+: 2025',sum(float(r['any_use_year_earlier'])>=50 for r in eu),'2026',sum(float(r['any_use'])>=50 for r in eu))
print('ranked 2026',[(r['country'],r['any_use']) for r in sorted(L,key=lambda r:-float(r['any_use'])) if r['year']=='2026'])
print('biggest rises',[(r['country'],r['any_use_year_earlier'],r['any_use'],r['change_points']) for r in sorted(both,key=lambda r:-float(r['change_points']))[:7]])
print('doubled',[(r['country'],round(float(r['any_use'])/float(r['any_use_year_earlier']),2)) for r in both if float(r['any_use'])>=2*float(r['any_use_year_earlier'])])
print('16 to 24, EU members',sorted((float(r['age_16_to_24']),r['country']) for r in eu))
for g in('16 to 24','25 to 34','35 to 44','45 to 54','55 to 64','65 to 74','75 to 89','Women','Men','Low','High','Manual','Non-manual'): print('EU',g,v('2025','EU',g),v('2026','EU',g),round(v('2026','EU',g)-v('2025','EU',g),2))
print('EU any, private, work, study',[(y,[v(y,'EU',T,k) for k in('any_use','private','work','study')]) for y in('2025','2026')])
print('Finland retired or not working: private, work',[(y,v(y,'FI','Retired or not working','private'),v(y,'FI','Retired or not working','work')) for y in('2025','2026')])
R=['no_need','did_not_know_they_existed','did_not_know_how','privacy_or_security','ethics','other']
for c,g in(('EU',T),('ES',T),('ES','Student'),('FI',T),('FI','Student')): print('reasons',c,g,[(y,[w[y,c,g][k] for k in R]) for y in('2025','2026')])
s=lambda y:sorted(sum(float(r[k] or 0) for k in R) for r in W if r['year']==y and r['group']==T)
print('reasons add up to, by country: 2025 %.0f-%.0f, 2026 %.0f-%.0f'%(s('2025')[0],s('2025')[-1],s('2026')[0],s('2026')[-1]))
print('doubtful',sorted({(f,r['country'],r['year']) for f,t in(('use',U),('reasons',W)) for r in t if r['doubtful']=='true'}))
print('EU members with a 75 to 89 figure in 2026',sum(1 for r in eu if u.get(('2026',r['country_code'],'75 to 89'),{}).get('any_use')))
E
```
