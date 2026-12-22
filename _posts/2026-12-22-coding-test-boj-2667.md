---
layout: post
title: "단지번호붙이기 - 2667"
date: 2026-12-22 12:28:26 +0900
permalink: /coding-test/posts/boj-2667/
categories: ["코딩테스트", "백준"]
tags: ["백준", "Silver I"]
description: "백준 2667번 문제 풀이 (Silver I)"
coding_test_id: "boj-2667"
---
이 글은 [jeus1998/coding-test](https://github.com/jeus1998/coding-test/tree/main/%EB%B0%B1%EC%A4%80/Silver/2667.%E2%80%85%EB%8B%A8%EC%A7%80%EB%B2%88%ED%98%B8%EB%B6%99%EC%9D%B4%EA%B8%B0) 저장소의 풀이를 자동으로 가져온 기록입니다. 원본은 [Java 파일](https://github.com/jeus1998/coding-test/blob/main/%EB%B0%B1%EC%A4%80/Silver/2667.%E2%80%85%EB%8B%A8%EC%A7%80%EB%B2%88%ED%98%B8%EB%B6%99%EC%9D%B4%EA%B8%B0/%EB%8B%A8%EC%A7%80%EB%B2%88%ED%98%B8%EB%B6%99%EC%9D%B4%EA%B8%B0.java)에서 확인할 수 있습니다.

## 문제

### 문제 설명

<p>&lt;그림 1&gt;과 같이 정사각형 모양의 지도가 있다. 1은 집이 있는 곳을, 0은 집이 없는 곳을 나타낸다. 철수는 이 지도를 가지고 연결된 집의 모임인 단지를 정의하고, 단지에 번호를 붙이려 한다. 여기서 연결되었다는 것은 어떤 집이 좌우, 혹은 아래위로 다른 집이 있는 경우를 말한다. 대각선상에 집이 있는 경우는 연결된 것이 아니다. &lt;그림 2&gt;는 &lt;그림 1&gt;을 단지별로 번호를 붙인 것이다. 지도를 입력하여 단지수를 출력하고, 각 단지에 속하는 집의 수를 오름차순으로 정렬하여 출력하는 프로그램을 작성하시오.</p>

<p style="text-align: center;"><img alt="" src="https://acmicpc.net/upload/images/ITVH9w1Gf6eCRdThfkegBUSOKd.png" style="height:192px; width:409px"></p>

### 입력 

 <p>첫 번째 줄에는 지도의 크기 N(정사각형이므로 가로와 세로의 크기는 같으며 5≤N≤25)이 입력되고, 그 다음 N줄에는 각각 N개의 자료(0혹은 1)가 입력된다.</p>

### 출력 

 <p>첫 번째 줄에는 총 단지수를 출력하시오. 그리고 각 단지내 집의 수를 오름차순으로 정렬하여 한 줄에 하나씩 출력하시오.</p>

## 풀이 코드

```java
import java.io.*;
import java.util.*;
public class Main {
	private static final int[] arx = {-1,1,0,0};
	private static final int[] ary = {0,0,-1,1};
	public static void main(String[] args) throws IOException {
		var br = new BufferedReader(new InputStreamReader(System.in));
		int n = Integer.parseInt(br.readLine());
		int[][] map = new int[n][n];
		for(int i = 0; i < n; i++) {
			char [] input = br.readLine().toCharArray();
			for(int j = 0; j < n; j++) {
				map[i][j] = input[j] - '0';
			}
		}
		Queue<int[]> queue = new LinkedList<>();
		ArrayList<Integer> list = new ArrayList<>();
		for(int i = 0; i < n; i++) {
			for(int j = 0; j < n; j++) {
				if(map[i][j] == -1 || map[i][j] == 0) continue;
				map[i][j] = -1;
				queue.add(new int[] {i, j});
				int count = 1;
				while(!queue.isEmpty()) {
					int[] cur = queue.poll();
					for(int k = 0; k < 4; k++) {
						int nx = cur[0] + arx[k];
						int ny = cur[1] + ary[k];
						if(nx < 0 || ny < 0 || nx >= n || ny >= n) continue;
						if(map[nx][ny] == -1 || map[nx][ny] == 0) continue;
						map[nx][ny] = -1;
						queue.add(new int[] {nx, ny});
						count++;
					}
				}
				list.add(count);
			}
		}
		StringBuilder sb = new StringBuilder();
		sb.append(list.size()).append("\n");
		Collections.sort(list);
		for(int i = 0; i < list.size(); i++) {
			sb.append(list.get(i)).append("\n");
		}
		System.out.println(sb);
	}
}
```
