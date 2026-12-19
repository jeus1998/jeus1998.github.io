---
layout: post
title: "괄호 - 9012"
date: 2026-12-20 07:09:24 +0900
permalink: /coding-test/posts/boj-9012/
categories: ["코딩테스트", "백준"]
tags: ["백준", "Silver IV"]
description: "백준 9012번 문제 풀이 (Silver IV)"
coding_test_id: "boj-9012"
---
이 글은 [jeus1998/coding-test](https://github.com/jeus1998/coding-test/tree/main/%EB%B0%B1%EC%A4%80/Silver/9012.%E2%80%85%EA%B4%84%ED%98%B8) 저장소의 풀이를 자동으로 가져온 기록입니다. 원본은 [Java 파일](https://github.com/jeus1998/coding-test/blob/main/%EB%B0%B1%EC%A4%80/Silver/9012.%E2%80%85%EA%B4%84%ED%98%B8/%EA%B4%84%ED%98%B8.java)에서 확인할 수 있습니다.

## 문제

### 문제 설명

<p>괄호 문자열(Parenthesis String, PS)은 두 개의 괄호 기호인 ‘(’ 와 ‘)’ 만으로 구성되어 있는 문자열이다. 그 중에서 괄호의 모양이 바르게 구성된 문자열을 올바른 괄호 문자열(Valid PS, VPS)이라고 부른다. 한 쌍의 괄호 기호로 된 “( )” 문자열은 기본 VPS 이라고 부른다. 만일 x 가 VPS 라면 이것을 하나의 괄호에 넣은 새로운 문자열 “(x)”도 VPS 가 된다. 그리고 두 VPS x 와 y를 접합(concatenation)시킨 새로운 문자열 xy도 VPS 가 된다. 예를 들어 “(())()”와 “((()))” 는 VPS 이지만 “(()(”, “(())()))” , 그리고 “(()” 는 모두 VPS 가 아닌 문자열이다.&nbsp;</p>

<p>여러분은 입력으로 주어진 괄호 문자열이 VPS 인지 아닌지를 판단해서 그 결과를 YES 와 NO 로 나타내어야 한다.&nbsp;</p>

### 입력 

 <p>입력 데이터는 표준 입력을 사용한다. 입력은 T개의 테스트 데이터로 주어진다. 입력의 첫 번째 줄에는 입력 데이터의 수를 나타내는 정수 T가 주어진다. 각 테스트 데이터의 첫째 줄에는 괄호 문자열이 한 줄에 주어진다. 하나의 괄호 문자열의 길이는 2 이상 50 이하이다.&nbsp;</p>

### 출력 

 <p>출력은 표준 출력을 사용한다. 만일 입력 괄호 문자열이 올바른 괄호 문자열(VPS)이면 “YES”, 아니면 “NO”를 한 줄에 하나씩 차례대로 출력해야 한다.&nbsp;</p>

## 풀이 코드

```java
import java.io.*;
import java.util.*;
public class Main {
	private static final String NO = "NO";
	private static final String YES = "YES";
	public static void main(String[] args) throws IOException {
		var br = new BufferedReader(new InputStreamReader(System.in));
		int n = Integer.parseInt(br.readLine());
		StringBuilder sb = new StringBuilder();
		Stack<Character> stack = new Stack<>();
		for (int i = 0; i < n; i++) {
			char [] inputs = br.readLine().toCharArray();
			for (int j = 0; j < inputs.length; j++) {
				if(!stack.isEmpty() && stack.peek() == '(' && inputs[j] == ')') {
					stack.pop();
					continue;
				}
				stack.push(inputs[j]);
			}
			if(stack.isEmpty()) sb.append(YES);
			else sb.append(NO);
			sb.append("\n");
			stack.clear();
		}
		System.out.println(sb);
	}
}
```
