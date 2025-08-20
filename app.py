from flask import Flask, jsonify
from google.cloud import bigquery

app = Flask(__name__)

@app.route("/")
def home():
    return jsonify({"message": "Expert Search Application"})

@app.route("/search/<topic>")
def search(topic):
    """
    Gets stack overflow users that have answered questions on a topic

    Inputs:
        topic: A string with the topic of interest

    Outputs:
        results: A dictionary of users, the number of answers they've written on the post related and their top answers
    """
    query = """
                SELECT answers.owner_user_id AS user_id, COUNT(answers.owner_user_id) AS num_ans
                FROM `bigquery-public-data.stackoverflow.posts_questions` AS questions
                INNER JOIN `bigquery-public-data.stackoverflow.posts_answers` AS answers ON questions.id = answers.parent_id
                WHERE questions.tags LIKE '%{topic}%'
                GROUP BY answers.owner_user_id
            """
    # Create a "client" object
    client = bigquery.Client()

    # Set up the query (cancel the query if it would use too much of the quota, with the limit set to 1GB)
    safe_config = bigquery.QueryJobConfig(maximum_byte_billed=10**10)
    query_job = client.query(query, safe_config)

    results = query_job.to_dataframe().head()

    return jsonify({
        "results": results
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
