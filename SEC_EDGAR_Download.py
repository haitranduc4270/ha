# import requests
# import os
# import time
# import re

# # Thư mục lưu file text
# output_dir = "/dataset"
# os.makedirs(output_dir, exist_ok=True)

# # Headers để tuân thủ SEC guidelines
# headers = {
#     'User-Agent': 'Your Name your.email@domain.com',
#     'Accept-Encoding': 'gzip, deflate',
#     'Host': 'www.sec.gov'
# }

# def get_cik_from_ticker(ticker):
#     """Lấy CIK từ ticker symbol"""
#     try:
#         # Tìm CIK từ ticker bằng cách search SEC
#         url = f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&company={ticker}&type=10-K&dateb=&owner=exclude&count=1"
#         response = requests.get(url, headers=headers, timeout=10)
#         if response.status_code == 200:
#             # Extract CIK từ response
#             match = re.search(r'CIK=(\d+)', response.text)
#             if match:
#                 return match.group(1)
#     except Exception as e:
#         print(f"Error getting CIK for {ticker}: {e}")
#     return None

# def get_filings_list(cik, form_type="10-K", count=23):
#     """Lấy danh sách filings từ SEC API"""
#     try:
#         url = f"https://data.sec.gov/submissions/CIK{cik.zfill(10)}.json"
#         response = requests.get(url, headers=headers, timeout=10)
#         if response.status_code == 200:
#             data = response.json()
#             filings = []
#             if 'filings' in data and 'recent' in data['filings']:
#                 recent = data['filings']['recent']
#                 forms = recent.get('form', [])
#                 accession_numbers = recent.get('accessionNumber', [])
#                 filing_dates = recent.get('filingDate', [])
                
#                 for i, form in enumerate(forms):
#                     if form == form_type and len(filings) < count:
#                         filings.append({
#                             'accession': accession_numbers[i].replace('-', ''),
#                             'date': filing_dates[i]
#                         })
#             return filings
#     except Exception as e:
#         print(f"Error getting filings for CIK {cik}: {e}")
#     return []

# def download_text_filing(cik, accession_number, ticker, output_dir):
#     """Tải file text từ SEC EDGAR"""
#     try:
#         # URL để tải file text
#         # Format: https://www.sec.gov/Archives/edgar/data/{CIK}/{accession_no}/{accession_no}.txt
#         url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession_number}/{accession_number}.txt"
        
#         response = requests.get(url, headers=headers, timeout=30)
        
#         if response.status_code == 200:
#             # Lưu file text
#             filename = f"{ticker}_{accession_number}.txt"
#             filepath = os.path.join(output_dir, filename)
            
#             with open(filepath, 'w', encoding='utf-8', errors='ignore') as f:
#                 f.write(response.text)
            
#             print(f"✓ Đã tải: {filename} ({len(response.text)} ký tự)")
#             return True
#         else:
#             print(f"✗ Không tải được: {ticker} - Status: {response.status_code}")
#             return False
            
#     except Exception as e:
#         print(f"✗ Lỗi khi tải {ticker}: {e}")
#         return False

# # Danh sách tickers
# equity_ids = ['1316.HK','360.AX','3665.TW','4185.T','A.N','AA.N','AAL.OQ','AAON.OQ','AAP.N','AAPL.OQ','AAT.N','AAWW.OQ','ABBV.N','ABC.N','ABM.N','ABNB.OQ','ABT.N','ACA.N','ACCO.N','ACI.N','ACLS.OQ','ACM.N','ACTG.OQ','ADBE.OQ','ADC.N','ADI.OQ','ADM.N','ADP.OQ','ADSK.OQ','ADTN.OQ','ADVM.OQ','AE.A','AEE.N','AEIS.OQ','AEO.N','AEP.OQ','AES.N','AGCO.N','AGIO.OQ','AGNC.OQ','AGR.N','AHH.N','AILLP.PK','AIMC.OQ','AIN.N','AIR.N','AIRC.N','AIV.N','AJRD.N','AKAM.OQ','AKR.N','AL.N','ALB.N','ALCO.OQ','ALE.N','ALG.N','ALGT.OQ','ALK.N','ALLO.OQ','ALP_pq.N','ALSN.N','ALTR.OQ','ALX.N','AM.N','AMAT.OQ','AMD.OQ','AME.N','AMGN.OQ','AMH.N','AMN.N','AMR.N','AMRS.OQ','AMT.N','AMZN.OQ','ANET.N','ANF.N','ANSS.OQ','AOUT.OQ','APA.OQ','APD.N','APH.N','APOG.OQ','APRN.N','AQUA.N','AR.TO','ARCB.OQ','ARCH.N','ARE.N','ARMK.N','ARNC.N','AROC.N','ARR.N','ARW.N','ASGN.N','ASH.N','ASIX.N','ATGE.N','ATHX.OQ','ATI.N','ATKR.N','ATO.N','ATR.N','ATRC.OQ','ATSG.OQ','ATVI.OQ','AVA.N','AVAV.OQ','AVB.N','AVGO.OQ','AVID.OQ','AVLR.N','AVNS.N','AVNT.N','AVO.OQ','AVT.OQ','AVTR.N','AVYA.N','AWI.N','AWK.N','AWR.N','AXL.N','AXON.OQ','AXTA.N','AYI.N','AZEK.N','AZO.N','AZPN.OQ','AZTA.OQ','B.N','BA.N','BAH.N','BALL.N','BALY.N','BAND.OQ','BAX.N','BBBY.OQ','BBWI.N','BBY.N','BC.N','BCPC.OQ','BDC.N','BDN.N','BDX.N','BE.N','BEPC.N','BERY.N','BFb.N','BHE.N','BHVN.N','BIG.N','BIIB.OQ','BIO.N','BKD.N','BKH.N','BKI.N','BKNG.OQ','BKR.OQ','BLD.N','BLKB.OQ','BMI.N','BMY.N','BNFT.OQ','BOOM.OQ','BR.N','BRX.N','BRY.OQ','BSX.N','BSY.OQ','BTU.N','BV.N','BW.N','BWA.N','BWXT.N','BXP.N','BYD.N','CAG.N','CAH.N','CAKE.OQ','CAL.N','CALM.OQ','CAMP.OQ','CAR.OQ','CARR.N','CASY.OQ','CAT.N','CBRE.N','CBRL.OQ','CBZ.N','CC.N','CCF.A','CCI.N','CCK.N','CCL.N','CCRN.OQ','CDAY.N','CDNS.OQ','CDW.OQ','CE.N','CEIX.N','CENX.OQ','CEQP.N','CF.N','CHD.N','CHH.N','CHK.OQ','CHRA.N','CHRW.OQ','CHS.N','CHTR.OQ','CI.N','CL.N','CLDT.N','CLF.N','CLH.N','CLNE.OQ','CLR.N','CLW.N','CLX.N','CMC.N','CMCO.OQ','CMCSA.OQ','CMG.N','CMI.N','CMS.N','CMS_pb.N','CNC.N','CNDT.OQ','CNNE.N','CNP.N','CNSL.OQ','CNX.N','COHU.OQ','COLD.N','COMM.OQ','COO.N','COP.N','CORR.N','COST.OQ','COTY.N','COUP.OQ','CPB.N','CPE.N','CPK.N','CPS.N','CPT.N','CQP.A','CR.N','CRAI.OQ','CRI.N','CRK.N','CRL.N','CRM.N','CRMT.OQ','CRNC.OQ','CRS.N','CRUS.OQ','CSCO.OQ','CSGP.OQ','CSL.N','CSR.N','CSTL.OQ','CSX.OQ','CTA_pa.N','CTAS.OQ','CTLT.N','CTRA.N','CTS.N','CTSH.OQ','CTVA.N','CTXS.OQ','CUBE.N','CUZ.N','CVCO.OQ','CVGW.OQ','CVS.N','CVX.N','CWENa.N','CWT.N','CXW.N','CYRX.OQ','CZR.OQ','D.N','DAL.N','DAN.N','DAR.N','DASH.N','DBD.N','DBRG.N','DBX.OQ','DCI.N','DCO.N','DD.N','DE.N','DEI.N','DELL.N','DEN.N','DENN.OQ','DFIN.N','DGX.N','DHR.N','DIN.N','DINO.N','DIOD.OQ','DK.N','DKNG.OQ','DKS.N','DLB.N','DLR.N','DLTR.OQ','DMRC.OQ','DNB.N','DNOW.N','DOC.N','DOCU.OQ','DORM.OQ','DOW.N','DOX.OQ','DPZ.N','DRE.N','DRH.N','DT.N','DTE.N','DUK.N','DVA.N','DVN.N','DXC.N','DXCM.OQ','DXPE.OQ','EA.OQ','EAF.N','EAT.N','EBAY.OQ','ECL.N','ECVT.N','ED.N','EFX.N','EGLE.OQ','EGP.N','EIX.N','EL.N','ELS.N','ELTP.PK','EME.N','EMN.N','EMR.N','ENLC.N','ENOV.N','ENPH.OQ','ENR.N','ENS.N','EOG.N','EPAC.N','EPAM.N','EPC.N','EPD.N','EQIX.OQ','EQR.N','EQT.N','ERII.OQ','ES.N','ESE.N','ESI.N','ESRT.N','ESS.N','ESTE.N','ET.N','ETD.N','ETR.N','ETRN.N','ETSY.OQ','EVA.N','EVRG.N','EW.N','EXAS.OQ','EXC.OQ','EXEL.OQ','EXLS.OQ','EXPD.OQ','EXPE.OQ','EXR.N','EXTN.N','EXTR.OQ','EYE.OQ','F.N','FANG.OQ','FARM.OQ','FBHS.N','FCEL.OQ','FCN.N','FDP.N','FDS.N','FDX.N','FE.N','FELE.OQ','FET.N','FFIV.OQ','FICO.N','FIGS.N','FISV.OQ','FIX.N','FL.N','FLGT.OQ','FLO.N','FLR.N','FLS.N','FLWS.OQ','FMC.N','FND.N','FOLD.OQ','FOSL.OQ','FOXA.OQ','FRPT.OQ','FRT.N','FSLR.OQ','FSP.A','FSR.N','FSS.N','FSTR.OQ','FTDR.OQ','FTNT.OQ','FTV.N','FUL.N','FWONA.OQ','GATX.N','GBT.OQ','GBX.N','GCI.N','GCP.N','GD.N','GDDY.N','GE.N','GEF.N','GEL.N','GEO.N','GEOS.OQ','GES.N','GEVO.OQ','GHM.N','GIC.N','GIFI.OQ','GILD.OQ','GIS.N','GKOS.N','GLDD.OQ','GLW.N','GNK.N','GNTX.OQ','GOLF.N','GOOGL.OQ','GPC.N','GPI.N','GPK.N','GPOR.N','GPRE.OQ','GPS.N','GT.OQ','GTES.N','GTLS.N','GVA.N','GWW.N','GXO.N','H.N','HAIN.OQ','HAL.N','HAS.OQ','HCA.N','HD.N','HE.N','HES.N','HHC.N','HI.N','HIBB.OQ','HII.N','HIW.N','HLT.N','HLX.N','HNI.N','HOG.N','HOLX.OQ','HON.OQ','HOUS.N','HOV.N','HP.N','HPE.N','HPP.N','HPQ.N','HQY.OQ','HR.N','HRB.N','HRI.N','HRL.N','HSC.N','HSIC.OQ','HSII.OQ','HST.OQ','HSY.N','HT.N','HTZ.OQ','HUBB.N','HUM.N','HUN.N','HURN.OQ','HWKN.OQ','HWM.N','HZN.N','IAA.N','IAC.OQ','IBM.N','ICD.N','ICFI.OQ','ICHR.OQ','ICUI.OQ','IDA.N','IDCC.OQ','IEX.N','IFF.N','ILMN.OQ','INCY.OQ','INFN.OQ','INGN.OQ','INGR.N','INN.N','INSW.N','INTC.OQ','INTU.OQ','INVH.N','IOSP.OQ','IP.N','IPG.N','IPGP.OQ','IQV.N','IR.N','IRBT.OQ','IRDM.OQ','IRM.N','IRTC.OQ','ISRG.OQ','IT.N','ITI.OQ','ITRI.OQ','ITT.N','ITW.N','IVC.N','J.N','JBGS.N','JBHT.OQ','JBL.N','JBLU.OQ','JBT.N','JELD.N','JKHY.OQ','JLL.N','JNJ.N','JNPR.N','JWN.N','K.N','KAI.N','KALU.OQ','KBH.N','KBR.N','KDP.OQ','KE.OQ','KELYA.OQ','KEX.N','KEYS.N','KFY.N','KHC.OQ','KIM.N','KLAC.OQ','KMB.N','KMI.N','KMT.N','KMX.N','KNX.N','KO.N','KODK.N','KOP.N','KOS.N','KR.N','KRC.N','KRO.N','KSS.N','KW.N','KWR.N','LAD.N','LASR.OQ','LBRT.N','LCI.N','LDOS.N','LEA.N','LEG.N','LEN.N','LFUS.OQ','LH.N','LHCG.OQ','LHX.N','LII.N','LILA.OQ','LITE.OQ','LKQ.OQ','LLY.N','LMNR.OQ','LMT.N','LNG.A','LNN.N','LNT.OQ','LOCL.N','LOPE.OQ','LOW.N','LPI.N','LQDT.OQ','LRCX.OQ','LRN.N','LSCC.OQ','LSI.N','LTHM.N','LUMN.N','LUV.N','LVS.N','LW.N','LZB.N','M.N','MAA.N','MAC.N','MAN.N','MANH.OQ','MAR.OQ','MAS.N','MASI.OQ','MAT.OQ','MATX.N','MAXR.N','MBUU.OQ','MCD.N','MCFT.OQ','MCHP.OQ','MCK.N','MCO.N','MD.N','MDB.OQ','MDC.N','MDLZ.OQ','MDRX.OQ','MDU.N','MEDP.OQ','MEG.N','META.OQ','MGEE.OQ','MGM.N','MGRC.OQ','MHK.N','MHO.N','MIDD.OQ','MKC.N','MLI.N','MLKN.OQ','MLM.N','MLNK.N','MMM.N','MMP.N','MMS.N','MMSI.OQ','MNRO.OQ','MNST.OQ','MNTV.OQ','MOD.N','MODG.N','MOH.N','MOS.N','MOV.N','MPC.N','MPLX.N','MPW.N','MRC.N','MRCY.OQ','MRK.N','MRNA.OQ','MRO.N','MRVI.OQ','MSA.N','MSEX.OQ','MSFT.OQ','MSI.N','MSM.N','MTCH.OQ','MTD.N','MTDR.N','MTN.N','MTRN.N','MTRX.OQ','MTW.N','MTZ.N','MU.OQ','MUR.N','MWA.N','MYRG.OQ','NATI.OQ','NATR.OQ','NCLH.N','NCR.N','NEE.N','NESR.OQ','NEWR.N','NEX.N','NFE.OQ','NFG.N','NFLX.OQ','NG.A','NGL.N','NGVT.N','NI.N','NJR.N','NLOK.OQ','NLSN.N','NOC.N','NOV.N','NOVA.N','NOVT.OQ','NOW.N','NPO.N','NRG.N','NSC.N','NSIT.OQ','NSP.N','NTAP.OQ','NTCT.OQ','NTGR.OQ','NTLA.OQ','NTNX.OQ','NUE.N','NUS.N','NUVA.OQ','NVDA.OQ','NWE.OQ','NWL.OQ','NWN.N','NX.N','O.N','OC.N','ODP.OQ','OESX.OQ','OFC.N','OGE.N','OGS.N','OHI.N','OI.N','OII.N','OIS.N','OKE.N','OLED.OQ','OMC.N','OMCL.OQ','ON.OQ','ONTO.N','ORA.N','ORCL.N','OSG.N','OSK.N','OSUR.OQ','OTIS.N','OTTR.OQ','OUT.N','OVV.N','OXM.N','PAA.OQ','PACK.N','PAG.N','PAGP.OQ','PANL.OQ','PANW.OQ','PARA.OQ','PAYC.N','PAYX.OQ','PBH.N','PBI.N','PCAR.OQ','PCG.N','PCG_pa.A','PCH.OQ','PD.N','PDCO.OQ','PDM.N','PEAK.N','PEB.N','PECO.OQ','PEG.N','PEN.N','PENN.OQ','PEP.OQ','PETQ.OQ','PFE.N','PFGC.N','PG.N','PGRE.N','PGTI.N','PH.N','PII.N','PINC.OQ','PK.N','PKG.N','PKI.N','PLD.N','PLNT.N','PLOW.N','PLUG.OQ','PM.N','PNM.N','PNW.N','PODD.OQ','POR.N','POST.N','POWI.OQ','POWL.OQ','PPC.OQ','PPG.N','PPL.N','PRAA.OQ','PRGS.OQ','PRMW.TO','PRTC.L','PSA.N','PSN.N','PSX.N','PTC.OQ','PTCT.OQ','PTEN.OQ','PWSC.N','PXD.N','PZZA.OQ','QCOM.OQ','QRTEA.OQ','QRVO.OQ','QUOT.N','RAD.N','RARE.OQ','RBBN.OQ','RCL.N','REAL.OQ','REG.OQ','REGN.OQ','REVG.N','REXR.N','REYN.OQ','REZI.N','RGS.N','RH.N','RHI.N','RHP.N','RL.N','RLAY.OQ','RMBS.OQ','RMD.N','RMR.OQ','ROCK.OQ','ROG.N','ROIC.OQ','ROK.N','ROP.N','ROST.OQ','RPRX.OQ','RPT.N','RRC.N','RRGB.OQ','RRX.N','RS.N','RSG.N','RTX.N','RUN.OQ','RVNC.OQ','RYI.N','RYN.N','SAH.N','SAIC.N','SANM.OQ','SBAC.OQ','SBH.N','SBUX.OQ','SCHN.OQ','SCI.N','SCL.N','SCS.N','SCSC.OQ','SCTL.OQ','SCVL.OQ','SDGR.OQ','SEAS.N','SEE.N','SENEA.OQ','SFM.OQ','SGH.OQ','SHLDQ.PK','SHO.N','SHW.N','SHYF.OQ','SIBN.OQ','SIRE.N','SITC.N','SIX.N','SJI.N','SJM.N','SJW.N','SKT.N','SKY.N','SKYW.OQ','SLAB.OQ','SLB.N','SLCA.N','SLG.N','SLGN.N','SLP.OQ','SM.N','SMAR.N','SMG.N','SMP.N','SMTC.OQ','SNAP.N','SNBR.OQ','SNDR.N','SNPS.OQ','SO.N','SOCGP.PK','SOI.N','SONM.OQ','SONO.OQ','SOY.TO','SP.OQ','SPB.N','SPG.N','SPGI.N','SPLK.OQ','SPOK.OQ','SPPI.OQ','SPR.N','SPTN.OQ','SPWR.OQ','SPXC.N','SR.N','SRCL.OQ','SRE.N','SRLP.N','SSD.N','SSRM.OQ','SSTI.OQ','ST.N','STAA.OQ','STAR.N','STLD.OQ','STOR.N','STRL.OQ','STZ.N','SUI.N','SUM.N','SUMO.OQ','SUP.N','SWAV.OQ','SWCH.N','SWK.N','SWKS.OQ','SWN.N','SWX.N','SXC.N','SXT.N','SYK.N','SYY.N','T.N','TALO.N','TAP.N','TAST.OQ','TCMD.OQ','TCS.N','TDC.N','TDG.N','TDW.N','TECH.OQ','TELL.A','TEN.N','TER.OQ','TEX.N','TFX.N','TGI.N','TGNA.N','TGT.N','THC.N','THO.N','THR.N','THRM.OQ','THS.N','TILE.OQ','TJX.N','TKR.N','TMHC.N','TMO.N','TMST.N','TMUS.OQ','TMX.N','TNC.N','TNL.N','TOL.N','TPH.N','TPIC.OQ','TPR.N','TPX.N','TREX.N','TRGP.N','TRMB.OQ','TRN.N','TROX.N','TRS.OQ','TRU.N','TSCO.OQ','TSE.N','TSLA.OQ','TSN.N','TTC.N','TTEC.OQ','TTEK.OQ','TUP.N','TWI.N','TWLO.N','TWNK.OQ','TWOU.OQ','TWTR.N','TXN.OQ','TXT.N','TYL.N','UAL.OQ','UBER.N','UDR.N','UE.N','UFI.N','UGI.N','UIS.N','ULTA.OQ','UMH.N','UNF.N','UNFI.N','UNIT.OQ','UNP.N','UNVR.N','UPS.N','UPWK.OQ','URI.N','USFD.N','USNA.N','USX.N','UTL.N','UUUU.A','UVV.N','VAC.N','VC.OQ','VECO.OQ','VIAV.OQ','VICI.N','VLO.N','VMC.N','VMI.N','VMW.N','VNO.N','VRA.OQ','VRE.N','VREX.OQ','VRNT.OQ','VRSN.OQ','VRTV.N','VRTX.OQ','VSAT.OQ','VSEC.OQ','VST.N','VSTO.N','VTR.N','VTRS.OQ','VVI.N','VVV.N','VZ.N','WAB.N','WAT.N','WBA.OQ','WCC.N','WDAY.OQ','WDC.OQ','WEC.N','WELL.N','WEN.OQ','WES.N','WFRD.OQ','WGO.N','WH.N','WHR.N','WK.N','WLK.N','WLY.N','WM.N','WMB.N','WMK.N','WMS.N','WMT.N','WNC.N','WOLF.N','WOOF.OQ','WOW.N','WPC.N','WRE.N','WRK.N','WSC.OQ','WSM.N','WSR.N','WST.N','WTI.N','WTRG.N','WTS.N','WTTR.N','WWD.OQ','WY.N','WYNN.OQ','X.N','XEL.OQ','XGN.OQ','XHR.N','XOM.N','XPO.N','XRAY.OQ','XRX.OQ','XYL.N','YUM.N','ZBH.N','ZD.OQ','ZEN.N','ZG.OQ','ZI.OQ','ZM.OQ','ZTS.N','ZWS.N']

# print(f"Bắt đầu tải {len(equity_ids)} companies...")
# print("=" * 60)

# success_count = 0
# failed_count = 0

# for idx, equity_id in enumerate(equity_ids, 1):
#     print(f"\n[{idx}/{len(equity_ids)}] Đang xử lý: {equity_id}")
    
#     # Lấy CIK từ ticker
#     cik = get_cik_from_ticker(equity_id)
#     if not cik:
#         print(f"  ✗ Không tìm thấy CIK cho {equity_id}")
#         failed_count += 1
#         time.sleep(0.1)  # Rate limiting
#         continue
    
#     # Lấy danh sách filings
#     filings = get_filings_list(cik, form_type="10-K", count=23)
#     if not filings:
#         print(f"  ✗ Không tìm thấy filings cho {equity_id}")
#         failed_count += 1
#         time.sleep(0.1)
#         continue
    
#     # Tải từng filing (text file)
#     for filing in filings:
#         if download_text_filing(cik, filing['accession'], equity_id, output_dir):
#             success_count += 1
#         time.sleep(0.1)  # Rate limiting - SEC yêu cầu tối đa 10 requests/second
    
#     time.sleep(0.1)  # Delay giữa các companies

# print("\n" + "=" * 60)
# print(f"Hoàn thành!")
# print(f"Thành công: {success_count} files")
# print(f"Thất bại: {failed_count} companies")

from sec_edgar_downloader import Downloader
import sec_edgar_downloader._utils as sec_utils
import time

# ================================
# SEC-compliant User-Agent (BẮT BUỘC)
# ================================
_COMPANY_NAME = "Haposoft"
_CONTACT_EMAIL = "haitd@haposoft.com"

# Patch user-agent generator (v4.x bắt buộc)
sec_utils.generate_random_user_agent = (
    lambda: f"{_COMPANY_NAME} {_CONTACT_EMAIL}"
)

# ================================
# Initialize Downloader
# ================================
dl = Downloader("D:/ha")

# ================================
# DOWNLOAD FILINGS (ĐỪNG SPAM)
# ================================

# Apple - 8-K (5 filings gần nhất)
dl.get("8-K", "AAPL", amount=5)
time.sleep(1)

# Microsoft - 10-K (mới nhất)
dl.get("10-K", "MSFT", amount=1)
time.sleep(1)

# Visa - 10-Q (5 filings)
dl.get("10-Q", "V", amount=5)
time.sleep(1)

# Vanguard - 13F
dl.get("13F-HR", "0000102909", amount=2)
time.sleep(1)

print("✅ Hoàn thành tải filings")
