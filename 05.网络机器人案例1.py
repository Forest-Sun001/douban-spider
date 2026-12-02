import re
import requests
import csv
from lxml import html

MOVIE_LIST_FILE = "csv_data/movie_list.csv"
TMDB_TOP_URL = "https://movie.douban.com/top250"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/157.0.0.0 Safari/537.36 Edg/157.0.0.0"
}

# 保存电影数据为csv文件
def save_all_movies(all_movies):
    with open(MOVIE_LIST_FILE, "w", encoding="utf-8", newline="") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=['电影名称', '年份', '国家', '类型', '评分'])
        writer.writeheader()  # 写入表头
        writer.writerows(all_movies)  # 写入数据

# # 获取电影详情 反爬虫，无法获得详情页
# def get_movie_info(movie_info_url):
#     #发送请求，获取数据
#     movie_response = requests.get(movie_info_url,headers=HEADERS)
#     #解析数据，获取详情
#     movie_document = html.fromstring(movie_response.text)
#     movie_name = movie_document.xpath("//*[@id='content']/h1/span[1]/text()")
#     print(movie_name)

# 拆分列表页 p 标签里的 “年份 / 国家 / 类型”，例如：
# "1994 / 美国 / 犯罪 剧情" -> ("1994", "美国", "犯罪 剧情")
def split_year_country_genre(p_text_list):
    if not p_text_list:
        return "", "", ""

    parts = [part.strip() for part in p_text_list[0].split("/")]
    year_match = re.search(r"\d{4}", parts[0])

    year = year_match.group() if year_match else ""
    country = parts[1] if len(parts) > 1 else ""
    genre = parts[2] if len(parts) > 2 else ""
    return year, country, genre

# 组装返回电影详情
def build_movie_info(movie_name, movie_year_str, movie_country, movie_genre, movie_star):
    return {
        "电影名称": movie_name[0].strip() if movie_name else "",
        "年份": movie_year_str,
        "国家": movie_country,
        "类型": movie_genre,
        "评分": movie_star[0].strip() if movie_star else ""
    }

# 主函数，定义核心逻辑
def main():
    all_movies = []
    for start in range(0, 250, 25):
        #发送请求，获取高分电影榜单数据
        url = f"{TMDB_TOP_URL}?start={start}&filter="
        response = requests.get(url, headers=HEADERS, timeout=60)  # ③ 加 headers

        #解析数据，获取电影列表
        document = html.fromstring(response.text)
        movie_list = document.xpath("//*[@id='content']/div/div[1]/ol/li")

        #遍历电影列表，获取电影详情
        for movie in movie_list:
            movie_name = movie.xpath("./div/div[2]/div[1]/a/span[1]/text()")
            # p[1] 的第 2 个文本节点，内容形如 "1994 / 美国 / 犯罪 剧情"
            year_list = movie.xpath("./div/div[2]/div[2]/p[1]/text()[2]")
            movie_star = movie.xpath("./div/div[2]/div[2]/div/span[2]/text()")

            movie_year_str, movie_country, movie_genre = split_year_country_genre(year_list)

            movie_infor = build_movie_info(
                movie_name, movie_year_str, movie_country, movie_genre, movie_star
            )
            all_movies.append(movie_infor)
        print(f"已抓取 {len(all_movies)} 条")

    #保存数据为csv文件
    save_all_movies(all_movies)


if __name__ == "__main__":
    main()
