---
layout: post
title: "AC - 5430"
date: 2026-12-19 16:56:12 +0900
permalink: /coding-test/posts/boj-5430/
categories: ["코딩테스트", "백준"]
tags: ["백준", "Gold V"]
description: "백준 5430번 문제 풀이 (Gold V)"
coding_test_id: "boj-5430"
---
이 글은 [jeus1998/coding-test](https://github.com/jeus1998/coding-test/tree/main/%EB%B0%B1%EC%A4%80/Gold/5430.%E2%80%85AC) 저장소의 풀이를 자동으로 가져온 기록입니다. 원본은 [Java 파일](https://github.com/jeus1998/coding-test/blob/main/%EB%B0%B1%EC%A4%80/Gold/5430.%E2%80%85AC/AC.java)에서 확인할 수 있습니다.

## 문제

### 문제 설명

<p>선영이는 주말에 할 일이 없어서 새로운 언어 AC를 만들었다. AC는 정수 배열에 연산을 하기 위해 만든 언어이다. 이 언어에는 두 가지 함수 R(뒤집기)과 D(버리기)가 있다.</p>

<p>함수 R은 배열에 있는 수의 순서를 뒤집는 함수이고, D는 첫 번째 수를 버리는 함수이다. 배열이 비어있는데 D를 사용한 경우에는 에러가 발생한다.</p>

<p>함수는 조합해서 한 번에 사용할 수 있다. 예를 들어, "AB"는 A를 수행한 다음에 바로 이어서 B를 수행하는 함수이다. 예를 들어, "RDD"는 배열을 뒤집은 다음 처음 두 수를 버리는 함수이다.</p>

<p>배열의 초기값과 수행할 함수가 주어졌을 때, 최종 결과를 구하는 프로그램을 작성하시오.</p>

### 입력 

 <p>첫째 줄에 테스트 케이스의 개수 T가 주어진다. T는 최대 100이다.</p>

<p>각 테스트 케이스의 첫째 줄에는 수행할 함수 p가 주어진다. p의 길이는 1보다 크거나 같고, 100,000보다 작거나 같다.</p>

<p>다음 줄에는 배열에 들어있는 수의 개수 n이 주어진다. (0 ≤ n ≤ 100,000)</p>

<p>다음 줄에는 [x<sub>1</sub>,...,x<sub>n</sub>]과 같은 형태로 배열에 들어있는 정수가 주어진다. (1 ≤ x<sub>i</sub> ≤ 100)</p>

<p>전체 테스트 케이스에 주어지는 p의 길이의 합과 n의 합은 70만을 넘지 않는다.</p>

### 출력 

 <p>각 테스트 케이스에 대해서, 입력으로 주어진 정수 배열에 함수를 수행한 결과를 출력한다. 만약, 에러가 발생한 경우에는 error를 출력한다.</p>

## 풀이 코드

```java
import java.io.*;
import java.util.*;
public class Main {
	private static boolean flag = true;
	private static boolean front = true;
	private static final BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
	public static void main(String[] args) throws IOException {
		int t = Integer.parseInt(br.readLine()); // 테스트 케이스 개수
		StringBuilder sb = new StringBuilder();
		for(int i=0; i<t; i++) {
			flag = true;
			front = true;
			char [] commands = br.readLine().toCharArray(); // 명령어
			int n = Integer.parseInt(br.readLine()); // 배열에 들어있는 숫자 n
			ArrayDeque<Integer> deque = makeDeque(n, br.readLine()); // 숫자 배열로 변환
			ArrayDeque<Integer> answer = playDeque(commands, deque); // 함수 실행
			if(!flag) {
				sb.append("error").append("\n");
				continue;
			}
			sb.append("[");
			while(!deque.isEmpty()) {
				if(front)sb.append(deque.pollFirst());
				else sb.append(deque.pollLast());
				if(!deque.isEmpty()) sb.append(",");
			}
			sb.append("]").append("\n");
		}
		System.out.println(sb);
	}
	private static ArrayDeque<Integer> playDeque(char[] commands, ArrayDeque<Integer> deque) {
		for(char command : commands) {
			if(command == 'R') {
				front = !front;
				continue;
			}
			if(deque.isEmpty()) {
				flag = false;
				return deque;
			}
			if(front) {
				deque.pollFirst();
				continue;
			}
			deque.pollLast();
		}
		return deque;
	}

	private static ArrayDeque<Integer> makeDeque(int n, String input) {
		ArrayDeque<Integer> deque = new ArrayDeque<>();
		if(n==0) return deque;
		input = input.replace("[", "")
			.replace("]", "");
		String [] convert = input.split(",");
		for(int i=0; i<n; i++) {
			deque.add(Integer.parseInt(convert[i]));
		}
		return deque;
	}
}
```
