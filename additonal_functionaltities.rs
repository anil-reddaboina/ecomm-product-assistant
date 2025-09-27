New requirements :

1: Implement the Functionality to scrap the Linkedin jobs for a given job title and for a given location


BELOW ARE THE STEPS TO BE FOLLOWED:

Step1: Data collection from the web (Data extraction)
    a. we need to use the selenium webdriver to scrap the Linkedin jobs for a given job title and for a given location
    b. we need to use the beautifulsoup library to parse the HTML content of the job listings
    c. we need to use the pandas library to store the data in a dataframe
    d. we need to use the langchain library to store the data in a vector database

    c. the following details should be scraped for each job:
        a. Job title
        b. Job description
        c. Job location
        d. Job skills
        e. Job salary
        f. Job company
        g. Job website
        h. Job url
        i. Job posted date
        j. Job posted by
        k. Job posted by url

    Step2: Data storing (Data storage)
    a. use the datastax AstraDB vector database to store the data, need to create a new collection in the AstraDB vector database
    b. collection name should be "linkedin_jobs"
    c. Save the jobs to the AstraDB vector database



Stage 2. users can use the chatbox and they do prompt with inputs 
a. Data visualization (Data visualization)
    e. Visualize the most wanted skills for the given job title and location
        for example if the job description is "Senior Data Engineer" and the locaiton is "Germany" we have to scrap the Linkedin jobs for the given job title and location and analyse the most wanted skills for the given job title and location
        we have to list down the top 5 technical skills for this job title in the given job location
        example: python, SQL, DAtabricks, spark, Scala, airflow etc. 
The response out for the chatbox should be in the table format with the following columns:
    a. Job title
    b. Job description
    c. Job location
    d. Job skills
    e. Job salary
    f. Job company
    g. Job website
    h. Job url
    i. Job posted date
    j. Job posted by
    k. Job posted by url
