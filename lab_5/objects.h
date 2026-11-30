#ifndef LAB5_OBJECTS_H
#define LAB5_OBJECTS_H

#include <string>

class Base {
    int id_;
    static int next_id_;
    static int live_;
public:
    Base();
    explicit Base(const Base* other);
    Base(const Base& other);
    virtual ~Base();
    Base& operator=(const Base&) = delete;
    int id() const { return id_; }
    static int live() { return live_; }
    void nonvirtual() const;
    virtual void virtual_method() const;
    void call_nonvirtual() const;
    void call_virtual() const;
    virtual std::string classname() const;
    virtual bool isA(const std::string& name) const;
};

class Desc : public Base {
public:
    Desc();
    explicit Desc(const Desc* other);
    Desc(const Desc& other);
    ~Desc() override;
    void nonvirtual() const;
    void virtual_method() const override;
    void derived_only() const;
    std::string classname() const override;
    bool isA(const std::string& name) const override;
};

// Ещё один уровень показывает, почему classname()=="Desc" недостаточно.
class DeepDesc : public Desc {
public:
    DeepDesc();
    ~DeepDesc() override;
    std::string classname() const override;
    bool isA(const std::string& name) const override;
    // virtual_method унаследован от Desc без переопределения.
};

#endif
