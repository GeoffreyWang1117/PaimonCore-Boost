# Contributing to PaimonCore Boost

Thank you for your interest in contributing to PaimonCore Boost! This project aims to provide scientific CPU optimization inspired by the Genshin Impact idle boost phenomenon.

## 🎯 How to Contribute

### 🐛 Bug Reports
- Use the [GitHub Issues](https://github.com/GeoffreyWang1117/PaimonCore-Boost/issues) template
- Include your system specifications (CPU model, Windows version)
- Provide detailed steps to reproduce the issue
- Include performance monitoring logs if applicable

### 💡 Feature Requests
- Check existing issues to avoid duplicates
- Describe the use case and expected behavior
- Consider the impact on CPU thermal management
- Provide performance benchmarks if relevant

### 🧪 Performance Testing
- Test on different Intel hybrid CPU models (12th, 13th, 14th gen)
- Compare results across different workloads (gaming, compilation, rendering)
- Document system configurations and environmental factors
- Share benchmark data in standardized formats

### 📖 Documentation
- Improve README clarity and accuracy
- Translate documentation to other languages
- Add usage examples and tutorials
- Document performance optimization techniques

## 🔬 Development Guidelines

### Code Style
- Follow PEP 8 Python style guidelines
- Use meaningful variable names (e.g., `p_core_load`, `thermal_threshold`)
- Add docstrings for all functions and classes
- Include type hints for better code maintainability

### Testing Requirements
- Test on Intel 12th Gen+ hybrid CPUs
- Verify thermal safety limits
- Benchmark against baseline performance
- Test in various system load scenarios

### Performance Considerations
- Minimize CPU overhead of monitoring functions
- Implement proper thermal protection
- Ensure graceful degradation under high system load
- Validate performance improvements with statistical significance

## 🎮 Gaming & Application Testing

### Supported Scenarios
- Game performance optimization (especially older/poorly optimized titles)
- C++/Rust compilation acceleration
- Video rendering and encoding tasks
- Machine learning inference optimization

### Testing Methodology
1. Establish baseline measurements without PaimonCore
2. Run PaimonCore Boost in background
3. Measure performance improvements
4. Document system resource usage
5. Verify thermal stability

## 📊 Benchmark Data Format

When contributing performance data, please use this format:

```json
{
  "system_info": {
    "cpu_model": "Intel Core i7-12700H",
    "total_cores": 20,
    "p_cores": 6,
    "e_cores": 8,
    "windows_version": "Windows 11 22H2"
  },
  "test_scenario": "C++ Compilation",
  "baseline_time": 15.23,
  "optimized_time": 13.87,
  "improvement_percent": 8.93,
  "thermal_data": {
    "max_temp": 78,
    "avg_temp": 65
  }
}
```

## 🚀 Pull Request Process

1. **Fork** the repository
2. **Create** a feature branch: `git checkout -b feature/amazing-optimization`
3. **Commit** changes with clear messages: `git commit -m "Add GPU-aware P-core scheduling"`
4. **Test** thoroughly on your system
5. **Document** any configuration changes
6. **Submit** pull request with detailed description

### PR Requirements
- [ ] Code follows project style guidelines
- [ ] New features include appropriate tests
- [ ] Documentation updated (README, comments)
- [ ] Performance impact assessed
- [ ] Thermal safety verified

## 🛡️ Safety Guidelines

### Thermal Management
- Always implement temperature monitoring
- Set conservative thermal limits (< 85°C for most Intel CPUs)
- Provide emergency shutdown mechanisms
- Warn users about potential thermal impacts

### System Stability
- Test for extended periods (>30 minutes)
- Monitor for system crashes or instability
- Implement graceful shutdown on system events
- Avoid interfering with critical system processes

## 📋 Issue Labels

- `bug` - Something isn't working correctly
- `enhancement` - New feature or improvement
- `performance` - Performance-related issues or optimizations
- `thermal` - Temperature and cooling related
- `documentation` - Improvements to docs
- `gaming` - Game-specific optimizations
- `compilation` - Development/compilation optimizations
- `help wanted` - Looking for community contributions

## 🏆 Recognition

Contributors will be recognized in:
- README.md contributors section
- Release notes for significant contributions
- Special thanks for major performance improvements
- Gaming community showcases for novel optimizations

## 📞 Contact

- **GitHub Issues**: Technical discussions and bug reports
- **Project Maintainer**: [@GeoffreyWang1117](https://github.com/GeoffreyWang1117)

## 📄 License

By contributing to PaimonCore Boost, you agree that your contributions will be licensed under the Apache License 2.0.

---

*"Together, we can make every CPU as efficient as Paimon helping the Traveler!"* 🎮✨
