---
layout: post
title: "그림 - 1926"
date: 2026-12-21 12:19:53 +0900
permalink: /coding-test/posts/boj-1926/
categories: ["코딩테스트", "백준"]
tags: ["백준", "Silver I"]
description: "백준 1926번 문제 풀이 (Silver I)"
coding_test_id: "boj-1926"
---
이 글은 [jeus1998/coding-test](https://github.com/jeus1998/coding-test/tree/main/%EB%B0%B1%EC%A4%80/Silver/1926.%E2%80%85%EA%B7%B8%EB%A6%BC) 저장소의 풀이를 자동으로 가져온 기록입니다. 원본은 [Java 파일](https://github.com/jeus1998/coding-test/blob/main/%EB%B0%B1%EC%A4%80/Silver/1926.%E2%80%85%EA%B7%B8%EB%A6%BC/%EA%B7%B8%EB%A6%BC.java)에서 확인할 수 있습니다.

## 문제

### 문제 설명

<p>어떤 큰 도화지에 그림이 그려져 있을 때, 그 그림의 개수와, 그 그림 중 넓이가 가장 넓은 것의 넓이를 출력하여라. 단, 그림이라는 것은 1로 연결된 것을 한 그림이라고 정의하자. 가로나 세로로 연결된 것은 연결이 된 것이고 대각선으로 연결이 된 것은 떨어진 그림이다. 그림의 넓이란 그림에 포함된 1의 개수이다.</p>

### 입력 

 <p>첫째 줄에 도화지의 세로 크기 n(1 ≤ n ≤ 500)과 가로 크기 m(1 ≤ m ≤ 500)이 차례로 주어진다. 두 번째 줄부터 n+1 줄 까지 그림의 정보가 주어진다. (단 그림의 정보는 0과 1이 공백을 두고 주어지며, 0은 색칠이 안된 부분, 1은 색칠이 된 부분을 의미한다)</p>

### 출력 

 <p>첫째 줄에는 그림의 개수, 둘째 줄에는 그 중 가장 넓은 그림의 넓이를 출력하여라. 단, 그림이 하나도 없는 경우에는 가장 넓은 그림의 넓이는 0이다.</p>

## 풀이 코드

```java
import java.io.*;
import java.util.*;
public class Main {
	private static int [] arx = {-1,1,0,0};
	private static int [] ary = {0,0,-1,1};
	public static void main(String[] args) throws IOException {
		var br = new BufferedReader(new InputStreamReader(System.in));
		var st = new StringTokenizer(br.readLine());
		int n = Integer.parseInt(st.nextToken());
		int m = Integer.parseInt(st.nextToken());
		int [][] map = new int [n][m];
		for(int i=0; i<n; i++){
			st = new StringTokenizer(br.readLine());
			for(int j=0; j<m; j++){
				map[i][j] =Integer.parseInt(st.nextToken());
			}
		}
		int count = 0; // 그림의 개수
		int max = 0;   // 가장 넓은 그림의 넓이
		Queue<int[]> queue = new LinkedList<>();
		for(int i=0; i<n; i++) {
			for(int j=0; j<m; j++) {
				if(map[i][j] != 1) continue; // 방문한곳, 그림이 아닌 부위 continue
				count++;
				int tempSize = 1;
				map[i][j] = -1;
				queue.add(new int[] {i , j});
				while(!queue.isEmpty()){
					int [] cur = queue.poll();
					int x = cur[0];
					int y = cur[1];
					for(int k=0; k<4; k++){
						int nx = x + arx[k];
						int ny = y + ary[k];
						if(0 <= nx && 0 <= ny && nx < n && ny < m && map[nx][ny] == 1) {
							map[nx][ny] = -1;
							tempSize++;
							queue.add(new int[] {nx, ny});
						}
					}
				}
				max = Math.max(max, tempSize);
			}
		}
		System.out.println(count);
		System.out.println(max);
	}
}
```
