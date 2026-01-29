from sec_edgar_downloader import Downloader

# Initialize a downloader instance. If no argument is passed
# to the constructor, the package will download filings to
# the current working directory.
dl = Downloader("D:/ha")

# Get the latest supported filings, if available, for a
# specified list of tickers and CIKs (23: from year 2000 - 2022)
equity_ids = ['1316.HK','360.AX']
for equity_id in equity_ids:
    dl.get("10-K", equity_id, amount=23)
