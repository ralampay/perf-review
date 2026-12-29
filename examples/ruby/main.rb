def count_even(n)
  n.times.count { |i| { value: i }.fetch(:value).even? }
end

n = Integer(ENV.fetch("PERF_SIZE", "100000"))
result = count_even(n)
abort unless result == (n + 1) / 2
puts result
