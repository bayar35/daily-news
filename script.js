const listContainer = document.getElementById("news-list");

async function loadNews() {
    try {
        const response = await fetch("news.json");
        const newsData = await response.json();

        newsData.forEach(item => {
            const article = document.createElement("div");
            article.className = "news-item";

            article.innerHTML = `
                <div class="news-header">
                    <span class="channel-name">📺 ${item.channel}</span>
                </div>
                <h2>${item.title}</h2>
                <p>${item.summary}</p>
                <a href="${item.url}" target="_blank" class="yt-link">Watch on YouTube ↗</a>
            `;

            listContainer.appendChild(article);
        });
    } catch (error) {
        listContainer.innerHTML = "<p>Error loading news.json. Please run fetch_news.py first.</p>";
    }
}

loadNews();
