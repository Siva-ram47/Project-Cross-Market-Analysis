import streamlit as st
from streamlit_option_menu import option_menu
import pandas as pd
import mysql.connector
from datetime import date, timedelta
import altair as alt

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="*****",
    database="dev_analytics")
cursor = conn.cursor()


######################################## Page 1 ########################################

st.set_page_config(layout = 'wide')
####Sidebar navigation####
page = st.sidebar.radio("Navigation Menu", ["Market Overview", "SQL Query Runner", "Top 3 Crypto Analysis"])

####Market Overview####
if page == "Market Overview":

    st.title("🌍Cross Markert Analysis🔍")
    st.markdown(''':gray[Crypto.Oil.Stock market| Data Analytics]''')
    
    st.subheader("📊 Market Overview")
    st.write("This section shows stock indices, benchmarks, and overall market analytics.")

####date range user input####
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date", value="today", min_value=date(2020, 1, 1), max_value="today")
        start_date1= start_date.strftime("%Y-%m-%d")
    with col2:
        end_date = st.date_input("End Date", value="today", min_value=date(2020, 1, 1), max_value="today")
        end_date1= end_date.strftime("%Y-%m-%d")

####Stock prices, Oil prices and Bitcoin prices average price ####
    col1, col2, col3, col4 = st.columns(4)
    with col1:
          
        sql_query = """
                    SELECT ROUND(AVG(price_usd), 2) as avg_price
                    FROM crypto_prices 
                    WHERE coin_id = 'bitcoin' 
                    AND date >= %s 
                    AND date <= %s
                    """
        df = pd.read_sql(sql_query, con=conn, params=[start_date1, end_date1])
        result = df['avg_price'].iloc[0]
        st.metric(label="🪙**Bitcoin Avg ($)**", value=result)

    with col2:
          
        sql_query = """
                    SELECT ROUND(AVG(price_usd), 2) as avg_price
                    FROM oil_prices
                    WHERE date >= %s 
                    AND date <= %s
                    """

        df = pd.read_sql(sql_query, con=conn, params=[start_date1, end_date1])
        result = df['avg_price'].iloc[0]
        st.metric(label="🛢️**Oil Avg ($)**", value=result)

    with col3:
          
        sql_query = """
                    SELECT ROUND(AVG(close), 2) as avg_price
                    FROM stock_prices 
                    WHERE Ticker='^GSPC'
                    AND date >= %s 
                    AND date <= %s
                    """

        df = pd.read_sql(sql_query, con=conn, params=[start_date1, end_date1])
        result = df['avg_price'].iloc[0]
        st.metric(label="🇺🇸📈**S&P 500 Avg**", value=result)

    with col4:
          # Define query with named parameters (syntax varies by DB driver, e.g., :param or ?)
        sql_query = """
                    SELECT ROUND(AVG(close), 2) as avg_price
                    FROM stock_prices 
                    WHERE Ticker='^NSEI'
                    AND date >= %s 
                    AND date <= %s
                    """
        df = pd.read_sql(sql_query, con=conn, params=[start_date1, end_date1])
        result = df['avg_price'].iloc[0]
        st.metric(label="🇮🇳📈**NIFTY Avg**", value=result)


####Daily Market Snapshot table ####

    st.subheader("📋**Daily Market Snapshot**")
    sql_query = """
                SELECT distinct
                    s.date as Date,
                    round(s.close,2) as SP500,
                    round(s2.close,2)  as Nifty,
                    round(o.price_usd,2) as Oil_Price,
                    round(b.price_usd,2) as Bitcoin_Price
                FROM (select * from stock_prices where ticker = '^GSPC' and close is not null )  s
                JOIN (select * from stock_prices where ticker = '^NSEI' and close is not null) s2 ON s.date = s2.date
                JOIN oil_prices o ON s.date = o.date  
                JOIN (select * from crypto_prices where coin_id = 'bitcoin' and price_usd is not null ) b on s.date = b.date
                WHERE s.date IS NOT NULL 
                  AND s2.date IS NOT NULL 
                  AND o.date IS NOT NULL 
                  AND b.date IS NOT NULL
                ORDER BY s.date desc
                """
    df = pd.read_sql(sql_query, con=conn)
    st.dataframe(df)
 
####Daily Market table trend extra ####

    st.subheader("📑**Daily Market Trend**")
    df['Date'] = pd.to_datetime(df['Date'])
    df = df.sort_values('Date')
    
    df_norm = df.copy()
    cols = ['SP500', 'Nifty', 'Oil_Price', 'Bitcoin_Price']
    df_norm[cols] = df_norm[cols] / df_norm[cols].iloc[0] * 100
    st.line_chart(df_norm.set_index('Date')[cols])


######################################## Page 1 ########################################

# Page 2: SQL Query Runner
elif page == "SQL Query Runner":
    st.subheader("📌 Select your Query")
    st.markdown(''':gray[Predefined analytical SQL Queries - This section shows Crypto coins, Oil, Stock indexes trends and movements.]''')
    # st.write("")

    option = st.selectbox(
    "Select a Query",
    ("Q1 : Top 3 Cryptocurrencies by Market Capital",
     "Q2 : List all coins where circulating supply exceeds 90% of total supply",
     "Q3 : Get coins that are within 10% of their all-time-high (ATH)",
     "Q4 : Find the average market cap rank of coins with volume above $1B",
     "Q5 : Get the most recently updated coin",
     
     "Q6 : Find the highest daily price of Bitcoin in the last 365 days",     
     "Q7 : Calculate the average daily price of Ethereum in the past 1 year",    
     "Q8 : Show the daily price trend of Bitcoin in January 2025",    
     "Q9 : Find the coin with the highest average price over 1 year",
     "Q10 : Get the % change in Bitcoin’s price between April 2025 and 2026",
     
     "Q11 : Find the highest oil price in the last 5 years",
     "Q12 : Get the average oil price per year",
     "Q13 : Show oil prices during COVID crash (March–April 2020)",
     "Q14 : Find the lowest price of oil in the last 10 years",
     "Q15 : Calculate the volatility of oil prices (max-min difference per year)",
     
     "Q16 : Get all stock prices for a given ticker",
     "Q17 : Find the highest closing price for NASDAQ (^IXIC)",
     "Q18 : List top 5 days with highest price difference (high - low) for S&P 500 (^GSPC)",
     "Q19 : Get monthly average closing price for each ticker",
     "Q20 : Get average trading volume of NSEI in 2024",

     "Q21 : Compare Bitcoin vs Oil average price in 2025",
     "Q22 : Check if Bitcoin moves with S&P 500 (correlation idea)",
     "Q23 : Compare Ethereum and NASDAQ daily prices for 2025",
     "Q24 : Find days when oil price spiked and compare with Bitcoin price change",
     "Q25 : Compare top 3 coins daily price trend vs Nifty (^NSEI)",

     "Q26 : Compare stock prices (^GSPC) with crude oil prices on the same dates",
     "Q27 : Correlate Bitcoin closing price with crude oil closing price (same date)",
     "Q28 : Compare NASDAQ (^IXIC) with Ethereum price trends",
     "Q29 : Join top 3 crypto coins with stock indices for 2025",
     "Q30 : Multi-join: stock prices, oil prices, and Bitcoin prices for daily comparison"
     
    ),
    )

    if option == "Q1 : Top 3 Cryptocurrencies by Market Capital":
        sql_query ="""
            select market_cap_rank,market_cap, name 
            from cryptocurrencies 
            where market_cap_rank  <=3
            """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)

    if option == "Q2 : List all coins where circulating supply exceeds 90% of total supply":
        sql_query ="""
                select distinct name , round((circulating_supply/total_supply)*100,1) as percent
                from cryptocurrencies 
                having percent>90.0 order by percent
                """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)

    if option == "Q3 : Get coins that are within 10% of their all-time-high (ATH)":
        sql_query ="""
                select a.name from 
                (select distinct name ,current_price, round((ath*0.10),6) as ten_prcnt_ath
                from cryptocurrencies) as a
                where a.current_price < a.ten_prcnt_ath
                """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)

    if option == "Q4 : Find the average market cap rank of coins with volume above $1B":
        sql_query ="""
                SELECT round(avg(market_cap_rank)) as average_rank from  cryptocurrencies
                where total_volume > 1000000000
                """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)

    if option == "Q5 : Get the most recently updated coin":
        sql_query ="""
                select name,last_updated  from cryptocurrencies 
                where last_updated = (select max(last_updated) from cryptocurrencies)
                """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)


    if option == "Q6 : Find the highest daily price of Bitcoin in the last 365 days":
        sql_query ="""
                select * from crypto_prices where  coin_id='bitcoin' and price_usd=
                (select max(price_usd) as max_bitcoin_price from  crypto_prices 
                where coin_id='bitcoin' and date >= CURRENT_DATE()-365)
                """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)


    if option == "Q7 : Calculate the average daily price of Ethereum in the past 1 year":
        sql_query ="""
                select avg(price_usd) as avg_ethereum_price from  crypto_prices 
                where coin_id='ethereum' and date >= CURRENT_DATE()-365
                """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)


    if option == "Q8 : Show the daily price trend of Bitcoin in January 2025":

        from datetime import date, timedelta
        
        today = date.today()
        first_day_this_month = today.replace(day=1)
            
        last_day_prev_month = first_day_this_month - timedelta(days=1)
        first_day_prev_month = last_day_prev_month.replace(day=1)
        
        start_dt= first_day_prev_month.strftime("%Y-%m-%d")
        end_dt = last_day_prev_month.strftime("%Y-%m-%d")
    
        sql_query =f"""
                select *,
                LAG(price_usd) OVER (ORDER BY date) AS prev_day_price,
                ROUND((price_usd - LAG(price_usd) OVER (ORDER BY date)) / LAG(price_usd) OVER (ORDER BY date) * 100, 2) AS pct_change
                from
                (select coin_id, date, price_usd 
                from crypto_prices 
                where coin_id='bitcoin' and date >='{start_dt}' and date <= '{end_dt}'
                ) a
                order by date
                """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)


    if option == "Q9 : Find the coin with the highest average price over 1 year":
  
        sql_query ="""
                select coin_id,avg_price as highest_avg_price from 
                (
                select coin_id,avg(price_usd) as avg_price,
                 rank() over (order by avg(price_usd) desc ) as updated_rank 
                from  crypto_prices 
                where date >= CURRENT_DATE()-365
                group by coin_id
                ) a
                where updated_rank=1
                """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)


    if option == "Q10 : Get the % change in Bitcoin’s price between April 2025 and 2026":
  
        sql_query ="""
                select *,
                LAG(price_avg) OVER (ORDER BY yr) AS prev_yr_price,
                ROUND((price_avg - LAG(price_avg) OVER (ORDER BY yr)) / LAG(price_avg) OVER (ORDER BY yr) * 100, 4) AS pct_change
                from (select  year(date) as yr, month(date) as mnth , count(*) as cnt, avg(price_usd) as price_avg
                from crypto_prices 
                WHERE coin_id = 'bitcoin' and month(date)=4
                group by 1,2
                order by 1) a
                """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)

    if option == "Q11 : Find the highest oil price in the last 5 years":
        from datetime import date
        today = date.today()
        Prev_5yrs = today.year - 5
  
        sql_query =f"""select  max(price_usd) as highest_price_in_5yr from oil_prices where year(date)>={Prev_5yr}
                    """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)


    if option == "Q12 : Get the average oil price per year":

        sql_query ="""select year(date) as yr, avg(price_usd) as avg_price from oil_prices group by 1 order by 1;
                    """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)

    if option == "Q13 : Show oil prices during COVID crash (March–April 2020)":

        sql_query ="""select  * from oil_prices where year(date) =2020 and month(date) in (3,4)
                    """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)

    if option == "Q14 : Find the lowest price of oil in the last 10 years":
        from datetime import date
        
        today = date.today()
        Prev_10yrs = today.year - 10
        sql_query =f"""
                    select  min(price_usd) as Lowest_price_in_10yrs from oil_prices where year(date)>={Prev_10yrs} and price_usd>0
                    """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)

    if option == "Q15 : Calculate the volatility of oil prices (max-min difference per year)":
        sql_query ="""
                    select year(date) as yr, avg(price_usd) as avg_price , 
                    min(price_usd) as min_price , 
                    max(price_usd) as max_price,
                    (max(price_usd) - abs(min(price_usd)) ) as yr_diff ,
                    (max(price_usd) - abs(min(price_usd)) ) / NULLIF(AVG(price_usd), 0) * 100 AS percentage_volatility
                    from oil_prices  
                    group by 1 
                    order by 1
                    """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)


    if option == "Q16 : Get all stock prices for a given ticker":

        options = ["^GSPC", "^IXIC", "^NSEI"]
        st.markdown(''':gray[NASDAQ (^IXIC)| S&P 500 (^GSPC) | Nifty (^NSEI) ]''')
        choice = st.selectbox("Choose an Index Name :", options)      
        # ticker_name = input("Enter any of following ticker name (^GSPC, ^IXIC, ^NSEI ): ")
        
        sql_query =f"""
                    select  * from stock_prices where Ticker='{choice}' order by date desc
                    """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)


    if option == "Q17 : Find the highest closing price for NASDAQ (^IXIC)":
        sql_query ="""
                    select max(Close) as NASDAQ_High_CP from stock_prices where Ticker='^IXIC'
                    """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)

    if option == "Q18 : List top 5 days with highest price difference (high - low) for S&P 500 (^GSPC)":
        sql_query ="""
                    select * from (
                    select Ticker, Date, (high - low) as price_diff,
                    rank() over (order by (high-low) desc) as diff_rank
                    from stock_prices where Ticker='^GSPC') a
                    where diff_rank<=5
                    """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)

    if option == "Q19 : Get monthly average closing price for each ticker":
        sql_query ="""
                    select Ticker, month(Date), avg(close) as avg_close_price
                    from stock_prices  
                    group by 1,2
                    order by 1,2
                    """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)

    if option == "Q20 : Get average trading volume of NSEI in 2024":
        sql_query ="""
                    select Ticker, avg(volume) as avg_volume
                    from stock_prices 
                    where year(Date)=2024 and Ticker='^NSEI'
                    """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)

    if option == "Q21 : Compare Bitcoin vs Oil average price in 2025":
        sql_query ="""
                    select c.yr,c.avg_bitcoin_price,o.avg_oil_price from
                        (select year(Date) as yr,round(avg(price_usd),2) as avg_bitcoin_price from crypto_prices 
                        where coin_id in ('bitcoin') and year(Date)=2025 
                        group by yr) c
                    left join 
                        (select year(Date) as yr,round(avg(price_usd),2) as avg_oil_price from oil_prices 
                        where year(Date)=2025 
                        group by yr) o
                    on c.yr=o.yr
                    """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)


    if option == "Q22 : Check if Bitcoin moves with S&P 500 (correlation idea)":
        sql_query ="""
                    SELECT 
                        (SUM(CASE WHEN bitcoin_trend = oil_trend THEN 1 ELSE 0 END) / COUNT(*) )*100 AS agreement_pct
                    FROM  
                    (
                    select a.date ,
                    case when a.bitcoin_pct_change > 0 then "Positive" else "Negative" end as bitcoin_trend,
                    case when b.oil_pct_change > 0 then "Positive" else "Negative" end as oil_trend
                    from
                    (select  date, 
                    LAG(price_usd) OVER (ORDER BY date) AS prev_day_price,
                    ROUND((price_usd - LAG(price_usd) OVER (ORDER BY date)) / LAG(price_usd) OVER (ORDER BY date) * 100, 2) AS bitcoin_pct_change
                    from crypto_prices  where coin_id='bitcoin'
                    ) a
                    inner join 
                    (select  date, 
                    LAG(price_usd) OVER (ORDER BY date) AS prev_day_price,
                    ROUND((price_usd - LAG(price_usd) OVER (ORDER BY date)) / LAG(price_usd) OVER (ORDER BY date) * 100, 2) AS oil_pct_change
                    from oil_prices
                    ) b
                    on a.date=b.date and  a.date IS NOT NULL AND b.date IS NOT NULL
                    order by date
                    ) final
                    """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)


    if option == "Q23 : Compare Ethereum and NASDAQ daily prices for 2025":
        sql_query ="""
                    SELECT 
                        e.date,
                        e.price_usd AS eth_price,
                        n.close AS nasdaq_close
                    FROM crypto_prices e
                    JOIN stock_prices n 
                        ON e.date = n.date
                    WHERE e.coin_id = 'ethereum'
                      AND n.ticker = '^IXIC'
                      AND YEAR(e.date) = 2025
                    ORDER BY e.date
                    """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)


    if option == "Q24 : Find days when oil price spiked and compare with Bitcoin price change":
        sql_query ="""
            WITH oil_returns AS (
                SELECT 
                    date,
                    round((price_usd - LAG(price_usd) OVER (ORDER BY date)) / LAG(price_usd) OVER (ORDER BY date),2) AS oil_ret
                FROM oil_prices
            ),
            btc_returns AS (
                SELECT 
                    date,
                    round((price_usd - LAG(price_usd) OVER (ORDER BY date)) / LAG(price_usd) OVER (ORDER BY date),2) AS btc_ret
                FROM crypto_prices
                WHERE coin_id = 'bitcoin'
            ),
            oil_spikes AS (
                SELECT date, oil_ret
                FROM oil_returns
                WHERE oil_ret > 0.05 
            )
            SELECT 
                o.date,
                o.oil_ret AS oil_change,
                b.btc_ret AS btc_change
            FROM oil_spikes o
            JOIN btc_returns b ON o.date = b.date
            ORDER BY o.date
            """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)


    if option == "Q25 : Compare top 3 coins daily price trend vs Nifty (^NSEI)":
        sql_query ="""
                WITH coin_returns AS (
                    SELECT 
                        coin_id,
                        date,
                        (price_usd - LAG(price_usd) OVER (PARTITION BY coin_id ORDER BY date)) 
                        / LAG(price_usd) OVER (PARTITION BY coin_id ORDER BY date) AS ret_coin
                    FROM crypto_prices
                    WHERE coin_id IN ('bitcoin','ethereum','tether')   -- top 3 coins
                ),
                nifty_returns AS (
                    SELECT 
                        date,
                        (close - LAG(close) OVER (ORDER BY date)) / LAG(close) OVER (ORDER BY date) AS ret_nifty
                    FROM stock_prices
                    WHERE ticker = '^NSEI'
                )
                SELECT 
                    c.date,
                    c.coin_id,
                    c.ret_coin,
                    n.ret_nifty
                FROM coin_returns c
                JOIN nifty_returns n ON c.date = n.date
                WHERE c.ret_coin IS NOT NULL AND n.ret_nifty IS NOT NULL
                ORDER BY c.date, c.coin_id
                """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)

    if option == "Q26 : Compare stock prices (^GSPC) with crude oil prices on the same dates":
        sql_query ="""
                    WITH sp500_returns AS (
                        SELECT 
                            date,
                            (close - LAG(close) OVER (ORDER BY date)) / 
                            LAG(close) OVER (ORDER BY date) AS ret_sp500
                        FROM stock_prices
                        WHERE ticker = '^GSPC'
                          AND YEAR(date) = 2025
                    ),
                    oil_returns AS (
                        SELECT 
                            date,
                            (price_usd - LAG(price_usd) OVER (ORDER BY date)) / 
                            LAG(price_usd) OVER (ORDER BY date) AS ret_oil
                        FROM oil_prices
                        WHERE YEAR(date) = 2025
                    ),
                    joined AS (
                        SELECT 
                            s.date,
                            s.ret_sp500,
                            o.ret_oil
                        FROM sp500_returns s
                        JOIN oil_returns o ON s.date = o.date
                        WHERE s.ret_sp500 IS NOT NULL AND o.ret_oil IS NOT NULL
                    )
                    SELECT 
                        date,
                        ret_sp500,
                        ret_oil
                    FROM joined
                    ORDER BY date
                    """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)



    if option == "Q27 : Correlate Bitcoin closing price with crude oil closing price (same date)":
        sql_query ="""
            WITH btc_returns AS (
                SELECT 
                    date,
                    (price_usd - LAG(price_usd) OVER (ORDER BY date)) / 
                    LAG(price_usd) OVER (ORDER BY date) AS ret_btc
                FROM crypto_prices
                WHERE coin_id = 'bitcoin'
            ),
            oil_returns AS (
                SELECT 
                    date,
                    (price_usd - LAG(price_usd) OVER (ORDER BY date)) / 
                    LAG(price_usd) OVER (ORDER BY date) AS ret_oil
                FROM oil_prices
            ),
            joined AS (
                SELECT 
                    b.date,
                    b.ret_btc,
                    o.ret_oil
                FROM btc_returns b
                JOIN oil_returns o ON b.date = o.date
                WHERE b.ret_btc IS NOT NULL AND o.ret_oil IS NOT NULL
            )
            SELECT 
                SUM((ret_btc - (SELECT AVG(ret_btc) FROM joined)) * 
                    (ret_oil - (SELECT AVG(ret_oil) FROM joined))) / COUNT(*) 
                / ((SELECT STDDEV_POP(ret_btc) FROM joined) * 
                   (SELECT STDDEV_POP(ret_oil) FROM joined)) AS correlation
            FROM joined
            """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)

    if option == "Q28 : Compare NASDAQ (^IXIC) with Ethereum price trends":
        sql_query ="""
            WITH eth_returns AS (
            SELECT 
            date,
            (price_usd - LAG(price_usd) OVER (ORDER BY date)) / 
            LAG(price_usd) OVER (ORDER BY date) AS ret_eth
            FROM crypto_prices
            WHERE coin_id = 'ethereum'
            ),
            nasdaq_returns AS (
            SELECT 
            date,
            (close - LAG(close) OVER (ORDER BY date)) / 
            LAG(close) OVER (ORDER BY date) AS ret_nasdaq
            FROM stock_prices
            WHERE ticker = '^IXIC'
            )
            SELECT e.date, e.ret_eth, n.ret_nasdaq
            FROM eth_returns e
            JOIN nasdaq_returns n ON e.date = n.date
            WHERE e.ret_eth IS NOT NULL AND n.ret_nasdaq IS NOT NULL
            """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)

    if option == "Q29 : Join top 3 crypto coins with stock indices for 2025":
        sql_query ="""
                    WITH coin_returns AS (
                        SELECT 
                            coin_id,
                            date,
                            (price_usd - LAG(price_usd) OVER (PARTITION BY coin_id ORDER BY date)) /
                            LAG(price_usd) OVER (PARTITION BY coin_id ORDER BY date) AS ret_coin
                        FROM crypto_prices
                        WHERE coin_id IN ('bitcoin','ethereum','tether')
                          AND YEAR(date) = 2025
                    ),
                    index_returns AS (
                        SELECT 
                            ticker,
                            date,
                            (close - LAG(close) OVER (PARTITION BY ticker ORDER BY date)) /
                            LAG(close) OVER (PARTITION BY ticker ORDER BY date) AS ret_index
                        FROM stock_prices
                        WHERE ticker IN ('^GSPC','^IXIC','^NSEI') 
                          AND YEAR(date) = 2025
                    )
                    SELECT 
                        c.date,
                        c.coin_id,
                        c.ret_coin,
                        i.ticker,
                        i.ret_index
                    FROM coin_returns c
                    JOIN index_returns i ON c.date = i.date
                    WHERE c.ret_coin IS NOT NULL AND i.ret_index IS NOT NULL
                    ORDER BY c.date, c.coin_id, i.ticker
                    """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)

    if option == "Q30 : Multi-join: stock prices, oil prices, and Bitcoin prices for daily comparison":
        sql_query ="""
                    SELECT distinct
                    s.date,
                    s.close as NASDAQ_price_usd,
                    o.price_usd as oil_price_usd,
                    b.price_usd as bitcoin_price_usd
                FROM stock_prices s
                JOIN oil_prices o ON s.date = o.date  
                JOIN crypto_prices b ON s.date = b.date
                WHERE s.date IS NOT NULL 
                  AND o.date IS NOT NULL 
                  AND b.date IS NOT NULL
                  AND s.ticker = '^IXIC'
                  AND b.coin_id = 'bitcoin'
                ORDER BY s.date
                """
        df = pd.read_sql(sql_query,con =conn)
        st.dataframe(df)

# Page 3: Top 3 Crypto Analysis
elif page == "Top 3 Crypto Analysis":
    st.title("🪙 Top 3 Crypto Analysis")
    st.write("Daily price analysis for Top Cryptocurrencies.")

    options = ["bitcoin", "ethereum", "tether"]
    choice = st.selectbox("Choose any Crypto Coin :", options)      

    ####date range user input####
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Start Date", value="today", min_value=date(2020, 1, 1), max_value="today")
        start_date1= start_date.strftime("%Y-%m-%d")
    with col2:
        end_date = st.date_input("End Date", value="today", min_value=date(2020, 1, 1), max_value="today")
        end_date1= end_date.strftime("%Y-%m-%d")

    sql_query =f"""
                select  date as Date, price_usd as "Price ($)" from crypto_prices where coin_id='{choice}'
                AND date >= %s 
                AND date <= %s
                order by date desc
                """
    df = pd.read_sql(sql_query, con=conn, params=[start_date1, end_date1])
        
    sb=choice.upper()
    st.subheader(f"📈{sb} Price Trend")
    # Keep Date as string labels
    df['Date_str'] = pd.to_datetime(df['Date']).dt.strftime("%d-%m-%Y")

    # Display the line chart
    # st.line_chart(df, x='Date', y='Price ($)')

    # Use altair for full control over axis formatting
    chart = alt.Chart(df).mark_line().encode(
        x=alt.X('Date_str', title='Date'),
        y=alt.Y('Price ($)', title='Price')
    )
    
    st.altair_chart(chart, use_container_width=True)

    st.dataframe(df[['Date', 'Price ($)']])
