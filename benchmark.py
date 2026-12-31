"""Regenerate the README figure from a fixed fictional ledger."""
from datetime import date
from pathlib import Path
from statements import sample
from insights_engine import forecast
from merchant_model import report
from report import amount

def build():
    tx=sample(date(2026,12,31))
    history,error,_,_=forecast(tx)
    rows=report()
    print("Test weeks",len(history))
    print(error.round(2))
    print("Merchant matches",sum(x["ML"]==x["Expected"] for x in rows),"of",len(rows))
    parts=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 328" width="960" height="328" role="img" aria-label="Expense Ease forecasting experiment, eight test weeks">',
    '<rect width="960" height="328" rx="24" fill="#f5f4fd"/>',
    '<g font-family="Segoe UI,Arial,sans-serif" fill="#242748">']
    def t(x,y,label,size=15,color="#242748",weight=500):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}">{label}</text>')
    t(32,37,'EXPENSE EASE    /    FORECAST EXPERIMENT',13,'#5746bb',700)
    t(32,76,'Which weekly estimate came closest?',28,weight=700)
    t(32,105,'Average absolute error in INR across eight test weeks. Shorter bars mean smaller misses.',16)
    for j,(method,value) in enumerate(error.items()):
        y=137+j*48
        t(32,y+18,method,17)
        parts.append(f'<rect x="187" y="{y}" width="610" height="24" rx="7" fill="#e5e4f4"/>')
        fill=['#8176cb','#6654bd','#138574'][j]
        parts.append(f'<rect x="187" y="{y}" width="{value/error.max()*610:.1f}" height="24" rx="7" fill="{fill}"/>')
        t(825,y+18,amount(value),18,weight=700)
    t(32,300,'Fictional household  /  December 2026 snapshot  /  All outgoing payments included',14,'#555777')
    return ''.join(parts+['</g></svg>'])

if __name__=='__main__':
    Path(__file__).with_name('docs').joinpath('forecast.svg').write_text(build(),encoding='utf-8')
