CREATE ROLE pharma_etl LOGIN;

\password pharma_etl

CREATE DATABASE pharma_customer_intelligence
    ENCODING 'UTF8';

GRANT CONNECT ON DATABASE pharma_customer_intelligence
TO pharma_etl;

\connect pharma_customer_intelligence

CREATE SCHEMA pharma;

GRANT USAGE ON SCHEMA pharma TO pharma_etl;